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

/** 自分のホスト以外への通信を止める(解析タグや広告を Deploy Preview から飛ばさない)。 */
export const blockThirdParty = async (page: Page, baseURL: string): Promise<void> => {
  const origin = new URL(baseURL).origin;
  await page.route("**/*", (route) =>
    new URL(route.request().url()).origin === origin ? route.continue() : route.abort(),
  );
};
