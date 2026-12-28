import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
for (const width of [375, 1440]) {
	test("Dashboard " + width, async ({ page }) => {
		await page.setViewportSize({ width, height: 900 });
		await page.emulateMedia({ reducedMotion: "reduce" });
		await page.goto("/");
		await expect(page.locator(".price")).toBeVisible();
		await expect(page.locator(".plot")).toBeVisible();
		expect(
			await page.evaluate(() => document.documentElement.scrollWidth),
		).toBe(width);
		await page.keyboard.press("Control+k");
		await page.getByRole("textbox").fill("nova");
		await page.keyboard.press("Enter");
		await expect(page.locator(".asset-title h3")).toHaveText("NOVA");
		await page.getByText("1W", { exact: true }).click();
		await expect(page.locator("summary")).toContainText("5 sessions");
		await page.getByLabel("Add to watchlist").click();
		await page.reload();
		await page.getByRole("button", { name: "Watchlist", exact: true }).click();
		await expect(page.locator(".asset")).toHaveCount(1);
		// Let the page paint settle after the reload before running accessibility checks,
		// so axe evaluates the final theme background instead of a transitional canvas.
		await page.waitForTimeout(250);
		for (let i = 0; i < 2; i++) {
			const result = await new AxeBuilder({ page }).analyze();
			expect(result.violations.map((v) => [v.id, v.nodes[0].target])).toEqual(
				[],
			);
			await page.getByLabel("Switch theme").click();
		}
	});
}
