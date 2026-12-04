import { expect, test } from "@playwright/test";
import { blockThirdParty } from "./helpers";

// 相対パスで検証する(Deploy Preview の canonical や絶対 URL は本番を指すため)。

test.describe("主要ページ", () => {
  const pages = [
    { path: "/", title: "サブカル科学研究会のブログ" },
    { path: "/en/", title: "Subculture Science Research Group's Blog" },
    { path: "/post/20200613fasttext/", title: "Fasttextで文書分類問題までやったった" },
    { path: "/en/post/20200613fasttext/", title: "I even did a document classification problem with Fasttext" },
  ];

  for (const { path, title } of pages) {
    test(`${path} が 200 でタイトルが出る`, async ({ page, baseURL }) => {
      await blockThirdParty(page, baseURL!);
      const res = await page.goto(path);
      expect(res?.status()).toBe(200);
      await expect(page).toHaveTitle(new RegExp(title.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")));
    });
  }

  // 多言語サイトなので /sitemap.xml は各言語のサイトマップへのインデックス
  test("/sitemap.xml が 200 で、ja と en のサイトマップを指す", async ({ request }) => {
    const res = await request.get("/sitemap.xml");
    expect(res.status()).toBe(200);
    const body = await res.text();
    expect(body).toContain("<sitemapindex");
    expect(body).toContain("/ja/sitemap.xml</loc>");
    expect(body).toContain("/en/sitemap.xml</loc>");
  });

  for (const lang of ["ja", "en"]) {
    test(`/${lang}/sitemap.xml が 200 で記事を含む`, async ({ request }) => {
      const res = await request.get(`/${lang}/sitemap.xml`);
      expect(res.status()).toBe(200);
      const prefix = lang === "en" ? "/en" : "";
      expect(await res.text()).toContain(`${prefix}/post/20200613fasttext/</loc>`);
    });
  }
});

test.describe("アフィリエイトの広告表記", () => {
  test("本文より前、最初のアフィリエイトリンクより前に「広告」が見える", async ({ page, baseURL }) => {
    await blockThirdParty(page, baseURL!);
    const res = await page.goto("/post/ai_25/");
    expect(res?.status()).toBe(200);

    const disclosure = page.locator("[data-affiliate-disclosure]");
    await expect(disclosure).toHaveCount(1);
    await expect(disclosure).toBeVisible();
    await expect(disclosure).toContainText("広告");

    const firstAffiliate = page.locator('a[rel~="sponsored"]').first();
    await expect(firstAffiliate).toHaveCount(1);
    const disclosureFirst = await disclosure.evaluate(
      (d, a) => Boolean(d.compareDocumentPosition(a as Node) & Node.DOCUMENT_POSITION_FOLLOWING),
      await firstAffiliate.elementHandle(),
    );
    expect(disclosureFirst).toBe(true);

    // 本文(目次の見出し)より前にある
    const toc = page.locator("#TableOfContents");
    const beforeBody = await disclosure.evaluate(
      (d, t) => Boolean(d.compareDocumentPosition(t as Node) & Node.DOCUMENT_POSITION_FOLLOWING),
      await toc.elementHandle(),
    );
    expect(beforeBody).toBe(true);
  });
});

test.describe("LP", () => {
  for (const path of ["/lp/x-fav-rich/", "/lp/x-fav-browse/", "/lp/x-fav-rediscover/", "/lp/inkfit/"]) {
    test(`${path} が 200`, async ({ request }) => {
      const res = await request.get(path, { maxRedirects: 0 });
      expect(res.status()).toBe(200);
      expect(res.headers()["content-type"]).toContain("text/html");
    });
  }
});
