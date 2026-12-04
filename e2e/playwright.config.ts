import { defineConfig, devices } from "@playwright/test";

// BASE_URL は Deploy Preview(CI)か、手元の netlify dev。本番には向けない(A/B の計測を汚すため)。
const baseURL = process.env.BASE_URL;
if (!baseURL) {
  throw new Error("BASE_URL を指定する(例: https://deploy-preview-16--ssc-blog.netlify.app)");
}
if (/subcul-science\.com/.test(baseURL)) {
  throw new Error(`本番には向けない: ${baseURL}`);
}

export default defineConfig({
  testDir: "./tests",
  timeout: 30_000,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [["list"], ["github"]] : "list",
  use: { baseURL },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
