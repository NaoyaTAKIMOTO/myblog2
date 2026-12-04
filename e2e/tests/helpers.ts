import type { APIRequestContext, APIResponse, Page } from "@playwright/test";

/** リダイレクトを追わずに GET する(Location と Set-Cookie をそのまま見るため)。 */
export const getNoFollow = (
  request: APIRequestContext,
  path: string,
  headers: Record<string, string> = {},
): Promise<APIResponse> => request.get(path, { maxRedirects: 0, headers });

/** Location をパスとクエリに分ける。相対でも絶対でもよい。 */
export const parseLocation = (res: APIResponse, base: string): URL => {
  const loc = res.headers()["location"];
  if (!loc) throw new Error(`Location がない (status ${res.status()})`);
  return new URL(loc, base);
};

/** 振り分け先の Location(/lp/<variant>/)から variant を取り出す。形が違えば空文字。 */
export const variantOf = (loc: URL): string => loc.pathname.match(/^\/lp\/([^/]+)\/$/)?.[1] ?? "";

/** 自分のホスト以外への通信を止める(解析タグや広告を Deploy Preview から飛ばさない)。 */
export const blockThirdParty = async (page: Page, baseURL: string): Promise<void> => {
  const origin = new URL(baseURL).origin;
  await page.route("**/*", (route) =>
    new URL(route.request().url()).origin === origin ? route.continue() : route.abort(),
  );
};
