import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";

const tickerSchema = z
	.string()
	.trim()
	.min(1)
	.max(30)
	.regex(/^\^?[a-zA-Z0-9][a-zA-Z0-9.&-]{0,29}$/);

const actionSchema = z.discriminatedUnion("action", [
	z.object({ action: z.literal("list") }),
	z.object({
		action: z.literal("put"),
		ticker: tickerSchema,
		notes: z.string().max(500).nullable().optional(),
	}),
	z.object({
		action: z.literal("delete"),
		ticker: tickerSchema,
	}),
	z.object({
		action: z.literal("import"),
		confirm_import: z.literal(true),
		tickers: z.array(tickerSchema).min(1).max(100),
	}),
]);

const tokensSchema = z.object({
	access_token: z.string().min(1),
	refresh_token: z.string().min(1),
});

const itemSchema = z.object({
	ticker: z.string(),
	notes: z.string().nullable().optional(),
	added_at: z.string().nullable().optional(),
});

const listSchema = z.object({
	name: z.string(),
	items: z.array(itemSchema),
});

const importResultSchema = z.object({
	imported: z.array(z.string()),
	skipped: z.array(z.string()),
	total: z.number().int().nonnegative(),
});

const ACCESS_COOKIE = "aq_access";
const REFRESH_COOKIE = "aq_refresh";

function reply(data: object, status = 200) {
	return NextResponse.json(data, {
		status,
		headers: { "Cache-Control": "private, no-store" },
	});
}

export async function POST(req: NextRequest) {
	const origin = req.headers.get("origin");
	if (
		!origin ||
		origin !== req.nextUrl.origin ||
		req.headers.get("x-aq-session") !== "1" ||
		req.headers.get("content-type")?.split(";")[0] !== "application/json"
	) {
		return reply({ message: "Request blocked." }, 403);
	}

	const parsed = actionSchema.safeParse(await req.json().catch(() => null));
	if (!parsed.success) {
		return reply({ message: "Invalid watchlist request." }, 422);
	}
	const input = parsed.data;

	const secure = req.nextUrl.protocol === "https:";
	function setCookie(
		res: NextResponse,
		name: string,
		value: string,
		maxAge: number,
	) {
		res.cookies.set(name, value, {
			httpOnly: true,
			secure,
			sameSite: "strict",
			path: "/api/session",
			maxAge,
		});
	}
	function clear(res: NextResponse) {
		setCookie(res, ACCESS_COOKIE, "", 0);
		setCookie(res, REFRESH_COOKIE, "", 0);
		return res;
	}

	const base = process.env.AQ_ACCOUNT_API;
	if (!base) {
		return reply({ enabled: false, authenticated: false, items: [] }, 200);
	}
	if (!secure && !["localhost", "127.0.0.1"].includes(req.nextUrl.hostname)) {
		return reply({ message: "Use HTTPS to access synced watchlists." }, 403);
	}
	if (!URL.canParse(base)) {
		return reply({ message: "Watchlist sync unavailable." }, 503);
	}
	const endpoint = new URL(base);
	if (
		endpoint.protocol !== "https:" &&
		!(
			endpoint.protocol === "http:" &&
			["127.0.0.1", "localhost"].includes(endpoint.hostname)
		)
	) {
		return reply({ message: "Watchlist sync unavailable." }, 503);
	}

	const rt = req.cookies.get(REFRESH_COOKIE)?.value;
	let at = req.cookies.get(ACCESS_COOKIE)?.value;
	if (!rt && !at) {
		return reply(
			{ authenticated: false, message: "Sign in to sync your watchlist." },
			401,
		);
	}

	let rotated: { access_token: string; refresh_token: string } | null = null;

	async function refreshTokens(): Promise<string | null> {
		if (!rt) return null;
		const res = await fetch(new URL("/api/v1/auth/refresh", endpoint), {
			method: "POST",
			cache: "no-store",
			redirect: "error",
			signal: AbortSignal.timeout(10000),
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({ refresh_token: rt }),
		});
		if (!res.ok) return null;
		const pair = tokensSchema.safeParse(await res.json().catch(() => null));
		if (!pair.success) return null;
		rotated = pair.data;
		at = pair.data.access_token;
		return at;
	}

	function callBackend(bearer: string) {
		const headers: Record<string, string> = {
			Authorization: "Bearer " + bearer,
		};
		if (input.action === "list") {
			return fetch(new URL("/api/v1/watchlist", endpoint), {
				method: "GET",
				cache: "no-store",
				redirect: "error",
				signal: AbortSignal.timeout(10000),
				headers,
			});
		}
		if (input.action === "put") {
			headers["Content-Type"] = "application/json";
			return fetch(
				new URL(
					"/api/v1/watchlist/" + encodeURIComponent(input.ticker),
					endpoint,
				),
				{
					method: "PUT",
					cache: "no-store",
					redirect: "error",
					signal: AbortSignal.timeout(10000),
					headers,
					body: JSON.stringify({ notes: input.notes ?? null }),
				},
			);
		}
		if (input.action === "delete") {
			return fetch(
				new URL(
					"/api/v1/watchlist/" + encodeURIComponent(input.ticker),
					endpoint,
				),
				{
					method: "DELETE",
					cache: "no-store",
					redirect: "error",
					signal: AbortSignal.timeout(10000),
					headers,
				},
			);
		}
		headers["Content-Type"] = "application/json";
		return fetch(new URL("/api/v1/watchlist/import", endpoint), {
			method: "POST",
			cache: "no-store",
			redirect: "error",
			signal: AbortSignal.timeout(10000),
			headers,
			body: JSON.stringify({
				confirm_import: true,
				tickers: input.tickers,
			}),
		});
	}

	function attachCookies(res: NextResponse) {
		if (rotated) {
			setCookie(res, ACCESS_COOKIE, rotated.access_token, 900);
			setCookie(res, REFRESH_COOKIE, rotated.refresh_token, 604800);
		}
		return res;
	}

	try {
		const token = at ?? (await refreshTokens());
		if (!token) {
			return clear(
				reply(
					{ authenticated: false, message: "Session expired. Sign in again." },
					401,
				),
			);
		}

		let res = await callBackend(token);
		if (res.status === 401 && rt) {
			const fresh = await refreshTokens();
			if (!fresh) {
				return clear(
					reply(
						{ authenticated: false, message: "Session expired. Sign in again." },
						401,
					),
				);
			}
			res = await callBackend(fresh);
		}

		if (res.status === 401) {
			return clear(
				reply(
					{ authenticated: false, message: "Session expired. Sign in again." },
					401,
				),
			);
		}

		if (!res.ok) {
			const wait = res.headers.get("retry-after") ?? "60";
			const detail = (await res.json().catch(() => null))?.detail;
			const messages: Record<number, string> = {
				422:
					typeof detail === "string"
						? detail
						: "That symbol cannot be synced to your account.",
				429: "Too many requests. Try again in " + wait + " seconds.",
			};
			const out = attachCookies(
				reply(
					{
						message:
							messages[res.status] ??
							"Watchlist sync temporarily unavailable.",
					},
					res.status,
				),
			);
			if (res.status === 429) out.headers.set("Retry-After", wait);
			return out;
		}

		if (input.action === "delete") {
			return attachCookies(
				reply({ ok: true, removed: input.ticker.toUpperCase() }),
			);
		}
		const payload = await res.json();
		if (input.action === "list") {
			const data = listSchema.parse(payload);
			return attachCookies(
				reply({
					enabled: true,
					authenticated: true,
					name: data.name,
					items: data.items,
				}),
			);
		}
		if (input.action === "put") {
			return attachCookies(reply({ item: itemSchema.parse(payload) }));
		}
		return attachCookies(reply(importResultSchema.parse(payload)));
	} catch {
		return reply(
			{ message: "Watchlist sync temporarily unavailable. Please retry." },
			503,
		);
	}
}
