import { defineConfig } from "@playwright/test";
export default defineConfig({
	testDir: "tests",
	webServer: { command: "pnpm start", url: "http://localhost:3000" },
	use: {
		baseURL: "http://localhost:3000",
		launchOptions: { executablePath: process.env.CHROMIUM_PATH },
	},
	workers: 1,
});
