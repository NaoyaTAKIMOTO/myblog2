import { expect, test } from "@playwright/test";
import { getNoFollow, parseLocation } from "./helpers";

// netlify.toml の 301。広告とオーガニックの着地なので、1 段で rich に届くこと。
test.describe("301 リダイレクト", () => {
  for (const from of ["/x-fav/", "/lp/x-fav-lp/", "/lp/x-fav-simple/"]) {
    test(`${from} → /lp/x-fav-rich/`, async ({ request, baseURL }) => {
      const res = await getNoFollow(request, from);
      expect(res.status()).toBe(301);
      expect(parseLocation(res, baseURL!).pathname).toBe("/lp/x-fav-rich/");
    });
  }
});

// netlify/edge-functions/x-fav-ab.ts の振り分け。
const ARMS: Record<string, { arm: string; ct: string }> = {
  "x-fav-rich": { arm: "lp-rich", ct: "xfg-lprich" },
  "x-fav-browse": { arm: "lp-browse", ct: "xfg-lpbrowse" },
};

test.describe("A/B の振り分け(/x-fav-ab/)", () => {
  test("初回は 302 でどちらかのアームへ。UTM が残り、cookie が付き、再訪で同じアームへ", async ({
    playwright,
    baseURL,
  }) => {
    // cookie を持ち越さないよう、毎回まっさらな context を使う
    const fresh = await playwright.request.newContext({ baseURL });
    const res = await getNoFollow(fresh, "/x-fav-ab/?utm_content=test&utm_source=e2e");
    expect(res.status()).toBe(302);

    const loc = parseLocation(res, baseURL!);
    const variant = loc.pathname.match(/^\/lp\/([^/]+)\/$/)?.[1] ?? "";
    expect(Object.keys(ARMS)).toContain(variant);
    expect(loc.searchParams.get("utm_content")).toBe("test");
    expect(loc.searchParams.get("utm_source")).toBe("e2e");
    expect(loc.searchParams.get("arm")).toBe(ARMS[variant].arm);
    expect(loc.searchParams.get("ct")).toBe(ARMS[variant].ct);

    const setCookie = res.headersArray().filter((h) => h.name.toLowerCase() === "set-cookie");
    expect(setCookie.map((h) => h.value).join("\n")).toMatch(
      new RegExp(`lp_variant=${variant};.*Max-Age=2592000;.*Path=/`),
    );
    await fresh.dispose();

    // cookie を付けて再訪すると同じアームへ。cookie は付け直さない
    for (let i = 0; i < 3; i++) {
      const again = await playwright.request.newContext({ baseURL });
      const res2 = await getNoFollow(again, "/x-fav-ab/?utm_content=test", {
        cookie: `lp_variant=${variant}`,
      });
      expect(res2.status()).toBe(302);
      expect(parseLocation(res2, baseURL!).pathname).toBe(`/lp/${variant}/`);
      expect(res2.headers()["set-cookie"]).toBeUndefined();
      await again.dispose();
    }
  });

  // 片方のアームに固定される壊れ方(A/B が黙って無効になる)を見逃さないため。
  // 50/50 なら 20 回で片方しか出ない確率は 2 × 0.5^20 ≈ 2e-6。
  test("cookie なしで繰り返すと、両方のアームに振り分けられる", async ({ playwright, baseURL }) => {
    const seen = new Set<string>();
    for (let i = 0; i < 20 && seen.size < 2; i++) {
      const ctx = await playwright.request.newContext({ baseURL });
      const res = await getNoFollow(ctx, "/x-fav-ab/");
      expect(res.status()).toBe(302);
      seen.add(parseLocation(res, baseURL!).pathname);
      await ctx.dispose();
    }
    expect([...seen].sort()).toEqual(["/lp/x-fav-browse/", "/lp/x-fav-rich/"]);
  });

  test("知らない cookie の値は引き直す", async ({ playwright, baseURL }) => {
    const ctx = await playwright.request.newContext({ baseURL });
    const res = await getNoFollow(ctx, "/x-fav-ab/", { cookie: "lp_variant=x-fav-simple" });
    expect(res.status()).toBe(302);
    const variant = parseLocation(res, baseURL!).pathname.match(/^\/lp\/([^/]+)\/$/)?.[1] ?? "";
    expect(Object.keys(ARMS)).toContain(variant);
    expect(res.headers()["set-cookie"]).toMatch(new RegExp(`lp_variant=${variant}`));
    await ctx.dispose();
  });
});
