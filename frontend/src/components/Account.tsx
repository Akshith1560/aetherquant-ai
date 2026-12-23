"use client";
import { CircleUserRound, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { demo } from "../lib/market";

export type Profile = { display_name: string; email: string };
type Action = "login" | "register" | "logout" | "status";

export default function Account({
	onAuthChange,
}: {
	onAuthChange?: (user: Profile | null, enabled: boolean) => void;
}) {
	const [enabled, enable] = useState(false);
	const [user, setUser] = useState<Profile | null>(null);
	const [busy, setBusy] = useState(false);
	const [message, notice] = useState("");
	const [create, register] = useState(false);
	const popup = useRef<HTMLDialogElement>(null);
	const channel = useRef<BroadcastChannel | null>(null);
	const notify = useRef(onAuthChange);
	notify.current = onAuthChange;

	const run = useCallback(
		async (action: Action, fields: Record<string, FormDataEntryValue> = {}) => {
			async function request() {
				setBusy(true);
				try {
					const response = await fetch("/api/session", {
						method: "POST",
						headers: {
							"Content-Type": "application/json",
							"X-AQ-Session": "1",
						},
						body: JSON.stringify({ action, ...fields }),
					});
					const result = await response.json();
					if (!response.ok) {
						notice(result.message);
						return;
					}
					enable(result.enabled);
					setUser(result.user);
					notify.current?.(result.user, result.enabled);
					notice(result.message ?? "");
					if (action !== "status") {
						channel.current?.postMessage("changed");
						register(false);
					}
				} catch {
					notice("Connection interrupted. Check your connection and retry.");
				} finally {
					setBusy(false);
				}
			}
			if (navigator.locks) await navigator.locks.request("aq-session", request);
			else await request();
		},
		[],
	);
	useEffect(() => {
		const sync = () => {
			if (!document.hidden) void run("status");
		};
		if ("BroadcastChannel" in window) {
			channel.current = new BroadcastChannel("aq-login");
			channel.current.onmessage = sync;
		}
		document.addEventListener("visibilitychange", sync);
		sync();
		return () => {
			channel.current?.close();
			document.removeEventListener("visibilitychange", sync);
		};
	}, [run]);
	if (!enabled) return null;
	return (
		<>
			<button
				type="button"
				className="account"
				aria-label={user ? "Your account" : "Sign in"}
				onClick={() => popup.current?.showModal()}
			>
				<CircleUserRound size={21} />
				<span>{user ? "Account" : "Sign in"}</span>
			</button>
			<dialog
				ref={popup}
				aria-labelledby="account-title"
				onClose={() => {
					notice("");
					register(false);
					popup.current?.querySelector("form")?.reset();
				}}
			>
				<div className="row">
					<h2 id="account-title">
						{user ? "Your account" : create ? "Create account" : "Sign in"}
					</h2>
					<button
						type="button"
						aria-label="Close account"
						onClick={() => popup.current?.close()}
					>
						<X />
					</button>
				</div>
				{user ? (
					<section className="identity">
						<strong>{user.display_name}</strong>
						<p>{user.email}</p>
						<p>
							{demo
								? "Demo watchlists stay on this device."
								: "Account watchlist sync is active. Device-local symbols are only imported if you confirm."}
						</p>
						<button
							className="primary"
							type="button"
							disabled={busy}
							onClick={() => run("logout")}
						>
							Sign out
						</button>
					</section>
				) : (
					<form
						method="post"
						className="credentials"
						onSubmit={(e) => {
							e.preventDefault();
							if (!busy)
								void run(
									create ? "register" : "login",
									Object.fromEntries(new FormData(e.currentTarget)),
								);
						}}
					>
						{create && (
							<label>
								Display name
								<input
									required
									maxLength={80}
									name="display_name"
									autoComplete="nickname"
								/>
							</label>
						)}
						<label>
							Email
							<input
								type="email"
								required
								name="email"
								autoComplete="username"
							/>
						</label>
						<label>
							Password
							<input
								type="password"
								required
								minLength={10}
								maxLength={256}
								name="password"
								autoComplete={create ? "new-password" : "current-password"}
							/>
						</label>
						{create && <small>Use at least 10 characters.</small>}
						<button type="submit" className="primary" disabled={busy}>
							{create ? "Create account" : "Sign in"}
						</button>
						<button
							type="button"
							disabled={busy}
							onClick={() => {
								register(!create);
								notice("");
							}}
						>
							{create ? "Use existing account" : "Create account"}
						</button>
					</form>
				)}
				{message && <p role="alert">{message}</p>}
			</dialog>
		</>
	);
}
