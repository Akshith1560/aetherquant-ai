import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";

const action = z.discriminatedUnion("action", [
	z.object({
		action: z.literal("register"),
		display_name: z.string().trim().min(1).max(80),
		email: z.email(),
		password: z.string().min(10).max(256),
	}),
	z.object({
		action: z.literal("login"),
		email: z.email(),
		password: z.string().min(10).max(256),
	}),
	z.object({ action: z.literal("status") }),
	z.object({ action: z.literal("logout") }),
]);
const tokens = z.object({
	access_token: z.string().min(1),
	refresh_token: z.string().min(1),
});
const profile = z.object({ display_name: z.string(), email: z.string() });
const access = "aq_access";
const refresh = "aq_refresh";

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
	const parsed = action.safeParse(await req.json().catch(() => null));
	if (!parsed.success)
		return reply({ message: "Check your name, email and password." }, 422);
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
		setCookie(res, access, "", 0);
		setCookie(res, refresh, "", 0);
		return res;
	}
	const base = process.env.AQ_ACCOUNT_API;
	const rt = req.cookies.get(refresh)?.value;
	const at = req.cookies.get(access)?.value;
	if (!base) return reply({ enabled: false, user: null });
	if (!secure && !["localhost", "127.0.0.1"].includes(req.nextUrl.hostname))
		return reply({ message: "Use HTTPS to access accounts." }, 403);
	if (!URL.canParse(base))
		return reply({ message: "Accounts unavailable." }, 503);
	const endpoint = new URL(base);
	if (
		endpoint.protocol !== "https:" &&
		!(
			endpoint.protocol === "http:" &&
			["127.0.0.1", "localhost"].includes(endpoint.hostname)
		)
	)
		return reply({ message: "Accounts unavailable." }, 503);
	function send(path: string, body?: object, bearer?: string) {
		return fetch(new URL("/api/v1/auth/" + path, endpoint), {
			method: body ? "POST" : "GET",
			cache: "no-store",
			redirect: "error",
			signal: AbortSignal.timeout(10000),
			headers: bearer
				? { Authorization: "Bearer " + bearer }
				: { "Content-Type": "application/json" },
			body: body ? JSON.stringify(body) : undefined,
		});
	}
	function failure(res: Response) {
		const wait = res.headers.get("retry-after") ?? "60";
		const messages: Record<number, string> = {
			401: "Email or password is incorrect.",
			409: "This email is already registered.",
			422: "Check your account details.",
			429: "Too many requests. Try again in " + wait + " seconds.",
		};
		const response = reply(
			{ message: messages[res.status] ?? "Accounts temporarily unavailable." },
			res.status,
		);
		if (res.status === 429) response.headers.set("Retry-After", wait);
		return response;
	}
	const signedOut = () => clear(reply({ enabled: true, user: null }));
	const localOnly = () =>
		clear(
			reply({
				enabled: true,
				user: null,
				message: "Signed out here. Server logout could not be confirmed.",
			}),
		);
	try {
		if (input.action === "logout") {
			if (!rt) return signedOut();
			const result = await send("logout", { refresh_token: rt });
			return result.ok || result.status === 401 ? signedOut() : localOnly();
		}
		if (input.action === "status") {
			if (!rt) return reply({ enabled: true, user: null });
			if (at) {
				const res = await send("me", undefined, at);
				if (res.ok)
					return reply({
						enabled: true,
						user: profile.parse(await res.json()),
					});
				if (res.status !== 401) return failure(res);
			}
		}
		const result =
			input.action === "status"
				? await send("refresh", { refresh_token: rt })
				: await send(input.action, input);
		if (!result.ok) {
			if (input.action === "status" && result.status === 401)
				return signedOut();
			return failure(result);
		}
		const pair = tokens.parse(await result.json());
		const me = await send("me", undefined, pair.access_token).catch(() => null);
		const user = me?.ok
			? profile.safeParse(await me.json().catch(() => null))
			: null;
		const response = user?.success
			? reply({ enabled: true, user: user.data })
			: reply(
					{ message: "Session saved. Reload to retry loading your profile." },
					503,
				);
		setCookie(response, access, pair.access_token, 900);
		setCookie(response, refresh, pair.refresh_token, 604800);
		return response;
	} catch {
		return input.action === "logout"
			? localOnly()
			: reply(
					{ message: "Accounts temporarily unavailable. Please retry." },
					503,
				);
	}
}
