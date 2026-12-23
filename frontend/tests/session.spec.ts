import { randomUUID } from "node:crypto";
import { test, expect } from "@playwright/test";

test.skip(!process.env.TEST_ACCOUNTS, "Requires disposable FastAPI");
for (const width of [375, 1440]) {
	test("Account lifecycle " + width, async ({ page, context }) => {
		await page.setViewportSize({ width, height: 900 });
		await page.emulateMedia({ reducedMotion: "reduce" });
		await page.goto("/");
		const email = randomUUID() + "@example.com";
		const password = randomUUID();
		const signIn = page.getByRole("button", { name: "Sign in", exact: true });
		await signIn.click();
		expect(
			await page.evaluate(() => document.documentElement.scrollWidth),
		).toBe(width);
		const dialog = page.getByRole("dialog");
		await dialog.getByText("Create account").click();
		await dialog.getByLabel("Display name").fill("Reader");
		await dialog.getByLabel("Email").fill(email);
		await dialog.getByLabel("Password").fill(password);
		await dialog.getByRole("button", { name: "Create account" }).click();
		await expect(dialog.getByText(email)).toBeVisible();
		const cookies = (await context.cookies()).filter((c) =>
			c.name.startsWith("aq_"),
		);
		expect(cookies.length).toBe(2);
		expect(
			cookies.every(
				(c) =>
					c.httpOnly && c.sameSite === "Strict" && c.path === "/api/session",
			),
		).toBeTruthy();
		await context.clearCookies({ name: "aq_access" });
		const other = await context.newPage();
		await other.emulateMedia({ reducedMotion: "reduce" });
		await Promise.all([page.reload(), other.goto("/")]);
		for (const tab of [page, other])
			await expect(
				tab.getByLabel("Your account", { exact: true }).first(),
			).toBeVisible();
		expect(
			(await context.cookies()).find((c) => c.name === "aq_refresh")?.value !==
				cookies.find((c) => c.name === "aq_refresh")?.value,
		).toBe(true);
		await page.bringToFront();
		await page.getByRole("button", { name: "Your account" }).click();
		await dialog.getByText("Sign out").click();
		await expect(dialog.getByLabel("Email")).toBeVisible();
		await other.bringToFront();
		await expect(other.getByRole("button", { name: "Sign in" })).toBeVisible();
		await other.close();
		await dialog.getByLabel("Email").fill(email);
		await dialog.getByLabel("Password").fill(password);
		await dialog.getByRole("button", { name: "Sign in" }).click();
		await expect(dialog.getByText(email)).toBeVisible();
		const res = await page.request.post("/api/session", {
			headers: { origin: "https://example.org", "x-aq-session": "1" },
			data: { action: "logout" },
		});
		expect(res.status()).toBe(403);
	});
}

test("A rejected refresh returns to guest mode", async ({ page, context }) => {
	await context.addCookies([
		{
			name: "aq_refresh",
			value: "expired",
			domain: "localhost",
			httpOnly: true,
			sameSite: "Strict",
			path: "/api/session",
		},
	]);
	await page.goto("/");
	await expect(page.getByRole("button", { name: "Sign in" })).toBeVisible();
	expect((await context.cookies()).some((c) => c.name === "aq_refresh")).toBe(
		false,
	);
	await expect(page.locator(".price")).toBeVisible();
});

test("A throttled sign-in can be retried", async ({ page }) => {
	await page.goto("/");
	await page.getByRole("button", { name: "Sign in" }).click();
	const dialog = page.getByRole("dialog");
	await dialog.getByText("Create account").click();
	await dialog.getByLabel("Display name").fill("Reader");
	await dialog.getByLabel("Email").fill(randomUUID() + "@example.com");
	await dialog.getByLabel("Password").fill(randomUUID());
	await page.route(
		"**/api/session",
		(route) =>
			route.fulfill({
				status: 429,
				json: { message: "Too many requests. Try again in 1 second." },
				headers: { "Retry-After": "1" },
			}),
		{ times: 1 },
	);
	const submit = dialog.getByRole("button", { name: "Create account" });
	await submit.click();
	await expect(dialog.getByRole("alert")).toContainText("Try again");
	await expect(submit).toBeEnabled();
	await submit.click();
	await expect(dialog.getByText("Sign out")).toBeVisible();
});

test("Watchlist session proxy enforces auth, opt-in import and demo guard", async ({
	page,
}) => {
	await page.goto("/");
	const blocked = await page.request.post("/api/session/watchlist", {
		headers: { origin: "https://example.org", "x-aq-session": "1" },
		data: { action: "list" },
	});
	expect(blocked.status()).toBe(403);

	const unauth = await page.evaluate(async () => {
		const res = await fetch("/api/session/watchlist", {
			method: "POST",
			headers: {
				"Content-Type": "application/json",
				"X-AQ-Session": "1",
			},
			body: JSON.stringify({ action: "list" }),
		});
		return res.status;
	});
	expect(unauth).toBe(401);

	const email = randomUUID() + "@example.com";
	const password = randomUUID();
	await page.getByRole("button", { name: "Sign in", exact: true }).click();
	const dialog = page.getByRole("dialog");
	await dialog.getByText("Create account").click();
	await dialog.getByLabel("Display name").fill("SyncTester");
	await dialog.getByLabel("Email").fill(email);
	await dialog.getByLabel("Password").fill(password);
	await dialog.getByRole("button", { name: "Create account" }).click();
	await expect(dialog.getByText(email)).toBeVisible();

	const results = await page.evaluate(async () => {
		const call = async (body: object) => {
			const res = await fetch("/api/session/watchlist", {
				method: "POST",
				headers: {
					"Content-Type": "application/json",
					"X-AQ-Session": "1",
				},
				body: JSON.stringify(body),
			});
			return { status: res.status, data: await res.json() };
		};
		const initial = await call({ action: "list" });
		const demoReject = await call({ action: "put", ticker: "NOVA" });
		const added = await call({ action: "put", ticker: "tcs.ns" });
		const imported = await call({
			action: "import",
			confirm_import: true,
			tickers: ["tcs.ns", "aapl"],
		});
		const afterImport = await call({ action: "list" });
		const removed = await call({ action: "delete", ticker: "AAPL" });
		const final = await call({ action: "list" });
		return {
			initial,
			demoReject,
			added,
			imported,
			afterImport,
			removed,
			final,
		};
	});

	expect(results.initial.status).toBe(200);
	expect(results.initial.data.items).toEqual([]);
	expect(results.demoReject.status).toBe(422);
	expect(results.added.status).toBe(200);
	expect(results.added.data.item.ticker).toBe("TCS.NS");
	expect(results.imported.status).toBe(200);
	expect(results.imported.data).toEqual({
		imported: ["AAPL"],
		skipped: ["TCS.NS"],
		total: 2,
	});
	expect(
		results.afterImport.data.items.map((i: { ticker: string }) => i.ticker),
	).toEqual(["AAPL", "TCS.NS"]);
	expect(results.removed.status).toBe(200);
	expect(
		results.final.data.items.map((i: { ticker: string }) => i.ticker),
	).toEqual(["TCS.NS"]);
});
