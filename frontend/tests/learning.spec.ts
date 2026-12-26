import { expect, test } from "@playwright/test";
import { errors, replay } from "../src/lib/evaluate";
import { lessons } from "../src/lib/lessons";

test("Walk-forward replay excludes current and future observations", () => {
	const a = replay([1, 2, 3, 4, 5, 6], 3);
	const b = replay([1, 2, 3, 100, 200, 300], 3);
	expect(a[0]).toEqual({ actual: 4, previous: 3, mean: 2, line: 4 });
	expect(b[0]).toEqual({ ...a[0], actual: 100 });
	expect(errors([3, -4])).toEqual({ mae: 3.5, rmse: Math.sqrt(12.5) });
	expect(errors([])).toBeNull();
	expect(replay([1, 2], 3)).toEqual([]);
});

test("Academy awards XP once and searches 60 definitions", async ({ page }) => {
	await page.setViewportSize({ width: 375, height: 850 });
	await page.goto("/academy");
	await expect(page.getByText("60 results")).toBeVisible();
	expect(lessons).toHaveLength(6);
	for (const lesson of lessons) {
		await page.getByRole("navigation").getByText(lesson.title).click();
		for (const [question, correct] of lesson.questions)
			await page
				.getByRole("group", { name: question, exact: true })
				.getByRole("button", { name: correct, exact: true })
				.click();
	}
	await expect(page.getByText(/180 XP/)).toBeVisible();
	await page.reload();
	await expect(page.getByText(/180 XP/)).toBeVisible();
	await page.getByLabel("Search glossary").fill("RMSE");
	await page.getByText("RMSE", { exact: true }).click();
	await expect(page.getByText(/Square root/)).toBeVisible();
	expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
		375,
	);
});

test("History range controls lab and export", async ({ page }) => {
	await page.goto("/");
	await page.getByText("Model lab", { exact: false }).click();
	await expect(page.getByText(/58 held-out/)).toBeVisible();
	await page.getByText("1W", { exact: true }).click();
	await expect(page.getByText(/Choose a longer/)).toBeVisible();
	await page.getByLabel("Earlier sessions").selectOption("3");
	await expect(page.getByText(/2 held-out/)).toBeVisible();
	const csv = await page.getByText(/Download selected/).getAttribute("href");
	expect(decodeURIComponent(csv ?? "").split("\r\n")).toHaveLength(6);
});

test("Only public shells and static assets are available offline", async ({
	page,
	context,
}) => {
	await page.emulateMedia({ reducedMotion: "reduce" });
	await page.goto("/academy");
	await page.evaluate(async () => {
		await navigator.serviceWorker.ready;
	});
	const paths = await page.evaluate(async () =>
		(await (await caches.open("aq-shell-v1")).keys()).map(
			(r) => new URL(r.url).pathname,
		),
	);
	expect(paths).toContain("/academy");
	expect(
		paths.every(
			(p) => p === "/" || p === "/academy" || p.startsWith("/_next/static/"),
		),
	).toBe(true);
	await context.setOffline(true);
	await page.reload();
	await page.getByLabel("Search glossary").fill("RMSE");
	await expect(page.getByText("RMSE", { exact: true })).toBeVisible();
});
