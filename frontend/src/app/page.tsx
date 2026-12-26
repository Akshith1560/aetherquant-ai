"use client";
import Link from "next/link";
import { Company, useDirectory } from "../components/Reference";
import { HistoryLab } from "../components/HistoryLab";
import Account, { type Profile } from "../components/Account";
import dynamic from "next/dynamic";
import { useCallback, useEffect, useState, useRef } from "react";
import {
	Bookmark,
	Search,
	Sun,
	Moon,
	X,
	BookOpen,
	Layers,
	ArrowUpRight,
	Orbit as Logo,
} from "lucide-react";
import { Chart } from "../components/Chart";
import { type History, load, names, symbols, demo } from "../lib/market";
const Orbit = dynamic(() => import("../components/Orbit"), { ssr: false });
const ranges = { "1W": 5, "1M": 21, "3M": 63, "6M": 126, "1Y": Infinity };
const DEMO_SYMBOLS = new Set(["AERO", "NOVA", "ATLS", "LUMA", "ORBT", "VYRA"]);
const currency = (n: number, c: string | null) =>
	c
		? new Intl.NumberFormat("en-US", { style: "currency", currency: c }).format(
				n,
			)
		: n.toFixed(2);
function change(data: History["bars"]) {
	const pct = (data[data.length - 1].close / data[0].close - 1) * 100;
	return (
		<span className={pct < 0 ? "loss" : "gain"}>
			{pct > 0 ? "+" : ""}
			{pct.toFixed(2)}%
		</span>
	);
}
function Panel({ data, symbol }: { data: History; symbol: string }) {
	const [range, period] = useState<keyof typeof ranges>("3M");
	const bars = data.bars.slice(-ranges[range]);
	const last = bars.at(-1);
	if (!last) return <p>No daily records for this symbol.</p>;
	const prices = bars.map((b) => b.close);
	return (
		<>
			<div className="price">
				{currency(last.close, data.currency)} {change(bars)}
			</div>
			<div className="row">
				<small>Adjusted close · {last.date}</small>
				<div className="ranges">
					{(Object.keys(ranges) as (keyof typeof ranges)[]).map((key) => (
						<button
							type="button"
							key={key}
							aria-pressed={range === key}
							onClick={() => period(key)}
						>
							{key}
						</button>
					))}
				</div>
			</div>
			<Chart bars={bars} key={range} />
			<div className="stats">
				{[
					["Period high", currency(Math.max(...prices), data.currency)],
					["Period low", currency(Math.min(...prices), data.currency)],
					["Latest volume", last.volume.toLocaleString("en-US")],
				].map(([label, value]) => (
					<div key={label}>
						<small>{label}</small>
						<strong>{value}</strong>
					</div>
				))}
			</div>
			<details>
				<summary>Daily data · {bars.length} sessions</summary>
				<div className="records">
					<table>
						<thead>
							<tr>
								<th>Date</th>
								<th>Adjusted close</th>
								<th>Volume</th>
							</tr>
						</thead>
						<tbody>
							{bars
								.slice()
								.reverse()
								.map((b) => (
									<tr key={b.date}>
										<td>{b.date}</td>
										<td>{currency(b.close, data.currency)}</td>
										<td>{b.volume.toLocaleString("en-US")}</td>
									</tr>
								))}
						</tbody>
					</table>
				</div>
			</details>
			<HistoryLab bars={bars} symbol={symbol} currency={data.currency} />
			<Company symbol={symbol} />
		</>
	);
}
export default function Home() {
	const [active, select] = useState(symbols[0]);
	const [localSaved, setLocalSaved] = useState<string[]>([]);
	const [accountSaved, setAccountSaved] = useState<string[]>([]);
	const [user, setUser] = useState<Profile | null>(null);
	const [syncBusy, setSyncBusy] = useState(false);
	const [syncNotice, setSyncNotice] = useState("");
	const [syncError, setSyncError] = useState("");
	const [importDismissed, setImportDismissed] = useState(false);
	const [list, filter] = useState(false);
	const [light, theme] = useState(false);
	const [motion, animate] = useState(false);
	const [online, network] = useState(true);
	const [query, search] = useState("");
	const [retry, refresh] = useState(0);
	const fetched = useRef(new Set<string>());
	const [items, update] = useState<Record<string, History | null>>({});
	const dialog = useRef<HTMLDialogElement>(null),
		learn = useRef<HTMLDialogElement>(null);
	const key = demo ? "demo-saved" : "market-saved";
	const syncedMode = Boolean(user && !demo);
	const saved = syncedMode ? accountSaved : localSaved;
	const importable =
		syncedMode && !importDismissed
			? localSaved.filter(
					(s) => !accountSaved.includes(s) && !DEMO_SYMBOLS.has(s),
				)
			: [];

	const fetchAccountWatchlist = useCallback(async () => {
		setSyncError("");
		try {
			const res = await fetch("/api/session/watchlist", {
				method: "POST",
				headers: {
					"Content-Type": "application/json",
					"X-AQ-Session": "1",
				},
				body: JSON.stringify({ action: "list" }),
			});
			if (!res.ok) {
				if (res.status === 401) setAccountSaved([]);
				return;
			}
			const payload = await res.json();
			if (Array.isArray(payload.items)) {
				setAccountSaved(
					payload.items.map((item: { ticker: string }) => item.ticker),
				);
			}
		} catch {
			setSyncError("Could not load synced watchlist.");
		}
	}, []);

	const handleAuthChange = useCallback(
		(nextUser: Profile | null) => {
			setUser(nextUser);
			setSyncError("");
			setSyncNotice("");
			if (!nextUser) {
				setAccountSaved([]);
				setImportDismissed(false);
				return;
			}
			if (!demo) void fetchAccountWatchlist();
		},
		[fetchAccountWatchlist],
	);

	useEffect(() => {
		const sync = () => network(navigator.onLine);
		const shortcut = (e: KeyboardEvent) => {
			if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
				e.preventDefault();
				if (!document.querySelector("dialog[open]"))
					dialog.current?.showModal();
			}
		};
		const reduced = matchMedia("(prefers-reduced-motion: reduce)");
		const check = () =>
			animate(
				!reduced.matches &&
					!document.hidden &&
					!!document.createElement("canvas").getContext("webgl2"),
			);
		sync();
		check();
		try {
			theme(localStorage.theme === "light");
			setLocalSaved(
				(localStorage.getItem(key) || "").split(",").filter(Boolean),
			);
		} catch {}
		window.addEventListener("online", sync);
		window.addEventListener("offline", sync);
		window.addEventListener("keydown", shortcut);
		reduced.addEventListener("change", check);
		document.addEventListener("visibilitychange", check);
		return () => {
			window.removeEventListener("online", sync);
			window.removeEventListener("offline", sync);
			window.removeEventListener("keydown", shortcut);
			reduced.removeEventListener("change", check);
			document.removeEventListener("visibilitychange", check);
		};
	}, [key]);
	useEffect(() => {
		if (retry > 0) fetched.current.delete(active);
		const ctrl = new AbortController();
		if (!online && !demo) return;
		for (const s of new Set([active, ...symbols, ...saved])) {
			if (fetched.current.has(s)) continue;
			const record = (v: History | null) => {
				if (!ctrl.signal.aborted) {
					fetched.current.add(s);
					update((prev) => ({ ...prev, [s]: v }));
				}
			};
			load(s, ctrl.signal)
				.then(record)
				.catch(() => record(null));
		}
		return () => ctrl.abort();
	}, [active, saved, online, retry]);
	const chosen = saved.includes(active);
	const data = items[active];
	function pick(s: string) {
		select(s);
		dialog.current?.close();
		search("");
	}

	async function toggleBookmark() {
		setSyncError("");
		setSyncNotice("");
		if (!syncedMode) {
			const next = chosen
				? localSaved.filter((s) => s !== active)
				: [active, ...localSaved];
			setLocalSaved(next);
			try {
				localStorage.setItem(key, next.join(","));
			} catch {}
			return;
		}
		const prev = accountSaved;
		const next = chosen ? prev.filter((s) => s !== active) : [active, ...prev];
		setAccountSaved(next);
		setSyncBusy(true);
		try {
			const res = await fetch("/api/session/watchlist", {
				method: "POST",
				headers: {
					"Content-Type": "application/json",
					"X-AQ-Session": "1",
				},
				body: JSON.stringify({
					action: chosen ? "delete" : "put",
					ticker: active,
				}),
			});
			const result = await res.json().catch(() => ({}));
			if (!res.ok) {
				setAccountSaved(prev);
				setSyncError(result.message ?? "Could not update synced watchlist.");
			}
		} catch {
			setAccountSaved(prev);
			setSyncError("Connection interrupted while syncing watchlist.");
		} finally {
			setSyncBusy(false);
		}
	}

	async function importLocalWatchlist() {
		if (!importable.length || syncBusy) return;
		setSyncBusy(true);
		setSyncError("");
		setSyncNotice("");
		try {
			const res = await fetch("/api/session/watchlist", {
				method: "POST",
				headers: {
					"Content-Type": "application/json",
					"X-AQ-Session": "1",
				},
				body: JSON.stringify({
					action: "import",
					confirm_import: true,
					tickers: importable,
				}),
			});
			const result = await res.json().catch(() => ({}));
			if (!res.ok) {
				setSyncError(result.message ?? "Could not import device watchlist.");
				return;
			}
			await fetchAccountWatchlist();
			setImportDismissed(true);
			const added = Array.isArray(result.imported) ? result.imported.length : 0;
			setSyncNotice(
				added === 1
					? "Imported 1 symbol to your account watchlist."
					: `Imported ${added} symbols to your account watchlist.`,
			);
		} catch {
			setSyncError("Connection interrupted while importing watchlist.");
		} finally {
			setSyncBusy(false);
		}
	}

	const q = query.trim().toUpperCase();
	const listings = useDirectory(q);
	const matches = symbols.filter((s) =>
		(s + " " + names[s]).toUpperCase().includes(q),
	);
	for (const ticker of Object.keys(listings))
		if (!matches.includes(ticker)) matches.push(ticker);
	if (!demo && /^\^?[A-Z0-9][A-Z0-9.&-]{0,29}$/.test(q) && !matches.includes(q))
		matches.push(q);
	return (
		<div className={light ? "shell light" : "shell"}>
			<main>
				<header>
					<div className="brand">
						<Logo size={29} /> AetherQuant <b>AI</b>
					</div>
					<button
						type="button"
						className="find"
						aria-label="Search symbols ⌘ K"
						aria-keyshortcuts="Meta+K Control+K"
						onClick={() => dialog.current?.showModal()}
					>
						<Search size={18} />
						<span>Search symbols</span>
						<kbd>⌘ K</kbd>
					</button>
					<button
						type="button"
						aria-label="Learn about this chart"
						onClick={() => learn.current?.showModal()}
					>
						<BookOpen size={20} />
					</button>
					<button
						type="button"
						aria-label="Switch theme"
						onClick={() => {
							theme(!light);
							try {
								localStorage.theme = light ? "dark" : "light";
							} catch {}
						}}
					>
						{light ? <Moon /> : <Sun />}
					</button>
					<Account onAuthChange={handleAuthChange} />
				</header>
				{!online && <p role="status">Offline · Network updates paused</p>}
				<section className="hero">
					<div>
						<small className="eyebrow">
							{demo
								? "Demo mode · Fictional data"
								: "Yahoo Finance · Daily data"}
						</small>
						<h1>Market overview</h1>
						<p>Explore price history across trading sessions.</p>
						<Link className="study-link" href="/academy">
							Open Academy →
						</Link>
					</div>
					<div className="orbit" aria-hidden="true">
						{motion ? <Orbit /> : <Logo size={126} strokeWidth={0.6} />}
					</div>
				</section>
				<div className="gridwrap">
					<article>
						<div className="row">
							<div>
								<h2>{active}</h2>
								<small>{names[active] ?? "Price history"}</small>
							</div>
							<button
								type="button"
								disabled={syncBusy}
								aria-label={
									chosen ? "Remove from watchlist" : "Add to watchlist"
								}
								aria-pressed={chosen}
								onClick={() => void toggleBookmark()}
							>
								<Bookmark fill={chosen ? "currentColor" : "none"} />
							</button>
						</div>
						{data ? (
							<Panel symbol={active} key={active} data={data} />
						) : data === null ? (
							<p role="alert">
								History unavailable. Check the symbol.{" "}
								<button
									type="button"
									onClick={() => {
										fetched.current.clear();
										refresh(retry + 1);
									}}
								>
									Retry
								</button>
							</p>
						) : (
							<div className="loading" role="status">
								Loading history…
							</div>
						)}
					</article>
					<aside>
						<div className="tabs">
							<button
								type="button"
								aria-pressed={!list}
								onClick={() => filter(false)}
							>
								<Layers size={17} />
								Markets
							</button>
							<button
								type="button"
								aria-pressed={list}
								onClick={() => filter(true)}
							>
								<Bookmark size={17} />
								Watchlist
							</button>
						</div>
						{list && importable.length > 0 && (
							<div className="sync-banner">
								<p>
									{importable.length === 1
										? "1 symbol is saved on this device."
										: `${importable.length} symbols are saved on this device.`}{" "}
									Import them to your account?
								</p>
								<div className="sync-actions">
									<button
										type="button"
										className="primary"
										disabled={syncBusy}
										onClick={() => void importLocalWatchlist()}
									>
										Import to account
									</button>
									<button
										type="button"
										disabled={syncBusy}
										onClick={() => setImportDismissed(true)}
									>
										Keep on device
									</button>
								</div>
							</div>
						)}
						{syncNotice && <p role="status">{syncNotice}</p>}
						{syncError && <p role="alert">{syncError}</p>}
						{list && !saved.length && (
							<p>
								{syncedMode
									? "Use the bookmark beside a symbol to save it to your account watchlist."
									: "Use the bookmark beside a symbol to save it here on this device."}
							</p>
						)}
						{(list ? saved : symbols).map((s) => {
							const item = items[s],
								bars = item?.bars.slice(-21),
								last = bars?.at(-1);
							return (
								<button
									type="button"
									className="asset"
									key={s}
									aria-pressed={s === active}
									onClick={() => pick(s)}
								>
									<span>
										<strong>{s}</strong>
										<small>{names[s]}</small>
									</span>
									{item && bars && last ? (
										<>
											<Chart small bars={bars} />
											<span>
												{currency(last.close, item.currency)}
												<br />
												{change(bars)}
											</span>
										</>
									) : (
										<small>
											{item === null
												? "Unavailable"
												: item
													? "No records"
													: "…"}
										</small>
									)}
								</button>
							);
						})}
						<small>
							{list && syncedMode
								? "Synced with your account · Change over the last 21 sessions"
								: "Change over the last 21 sessions"}
						</small>
					</aside>
				</div>
				<footer>
					For education only · No financial advice ·{" "}
					{demo
						? "Illustrative prices for fictional companies"
						: "Data may be delayed. The latest session may be incomplete."}
				</footer>
			</main>
			<dialog ref={dialog} aria-label="Search symbols">
				<div className="row">
					<input
						placeholder="Company or symbol"
						aria-label="Company or symbol"
						value={query}
						onChange={(e) => search(e.target.value)}
						onKeyDown={(e) => {
							if (e.key === "Enter" && matches[0]) pick(matches[0]);
						}}
					/>
					<button
						type="button"
						aria-label="Close search"
						onClick={() => dialog.current?.close()}
					>
						<X />
					</button>
				</div>
				{!matches.length && <p>No matches. Try another name.</p>}
				{matches.map((s) => (
					<button
						type="button"
						key={s}
						className="result"
						onClick={() => pick(s)}
					>
						{s} · {names[s] ?? listings[s] ?? "Look up ticker"}
						<ArrowUpRight size={18} />
					</button>
				))}
			</dialog>
			<dialog ref={learn} aria-label="Reading the chart">
				<div className="row">
					<h2>Reading the chart</h2>
					<button
						type="button"
						aria-label="Close lesson"
						onClick={() => learn.current?.close()}
					>
						<X />
					</button>
				</div>
				<p>
					Each point represents a daily close adjusted for events like stock
					splits. The percentage compares the first and last points shown.
				</p>
				<p>
					One week uses five sessions. One, three and six months use 21, 63 and
					126 sessions. One year shows all available sessions from the year.
				</p>
				<p>
					Volume counts shares exchanged in a session. A busy day alone tells
					you nothing about the direction of the next move.
				</p>
			</dialog>
		</div>
	);
}
