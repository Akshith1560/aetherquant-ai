import { defineConfig } from "@playwright/test";
export default defineConfig({
	testDir: "tests",
	timeout: 60000,
	webServer: [
		...(process.env.TEST_ACCOUNTS
			? [
					{
						command: "python ../scripts/test-session-api.py",
						url: "http://127.0.0.1:8123/readyz",
					},
				]
			: []),
		{
			command: "pnpm start",
			url: "http://localhost:3000",
			env: {
				AQ_ACCOUNT_API: process.env.TEST_ACCOUNTS
					? "http://127.0.0.1:8123"
					: "",
			},
		},
	],
	use: {
		baseURL: "http://localhost:3000",
		launchOptions: { executablePath: process.env.CHROMIUM_PATH },
	},
	workers: 1,
});
