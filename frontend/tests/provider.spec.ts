import { expect, test } from "@playwright/test";
test.skip(
	process.env.TEST_PROVIDER !== "1",
	"Requires a separate provider build",
);
test("Provider mode routes company search and keeps missing values distinct from zero", async ({
	page,
}) => {
	await page.emulateMedia({ reducedMotion: "reduce" });
	const base = "https://market.example.org/api/v1/market/";
	await page.route(base + "history/**", (route) =>
		route.fulfill({
			json: {
				currency: "INR",
				bars: [
					{ date: "2024-01-02", close: 23, volume: 0 },
					{ date: "2024-01-03", close: 24, volume: 22 },
				],
			},
		}),
	);
	await page.route(base + "search?*", (route) =>
		route.fulfill({ json: [{ symbol: "INFY.NS", name: "Infosys" }] }),
	);
	await page.route(base + "facts/INFY.NS", (route) =>
		route.fulfill({
			json: {
				name: "Infosys",
				currency: "INR",
				sector: "Technology",
				market_cap: null,
				trailing_pe: null,
				return_on_equity: 0,
				year_low: 18,
				year_high: 34,
			},
		}),
	);
	await page.goto("/");
	await page.getByRole("button", { name: /Search symbols/ }).click();
	await page.getByLabel("Company or symbol").fill("Infosys");
	await page.getByRole("button", { name: /INFY.NS/ }).click();
	await expect(page.getByRole("article").getByRole("heading")).toHaveText(
		"INFY.NS",
	);
	await page.getByText("Company facts", { exact: true }).click();
	await expect(page.getByText(/Infosys · Technology/)).toBeVisible();
	await expect(
		page.getByRole("row", { name: /Return on equity/ }),
	).toContainText("0%");
	await expect(
		page.getByRole("row", { name: /Market capitalization/ }),
	).toContainText("Unavailable");
	await expect(page.getByText(/Fictional data/)).toHaveCount(0);
});
