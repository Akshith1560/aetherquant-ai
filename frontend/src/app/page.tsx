"use client";
import DeviceProfile from "./DeviceProfile";
import dynamic from "next/dynamic";
import { useEffect, useState, useRef } from "react";
import {
	ArrowRight,
	ArrowUpRight,
	Bookmark,
	BookOpen,
	Layers,
	Moon,
	Orbit as Logo,
	Search,
	Sun,
	X,
} from "lucide-react";
import { Chart } from "../components/Chart";
import { type History, load, names, symbols, demo } from "../lib/market";
const Orbit = dynamic(() => import("../components/Orbit"), { ssr: false });
const ranges = { "1W": 5, "1M": 21, "3M": 63, "6M": 126, "1Y": Infinity };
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
function Panel({ data }: { data: History }) {
	const [range, period] = useState<keyof typeof ranges>("3M");
	const bars = data.bars.slice(-ranges[range]);
	const last = bars.at(-1);
	if (!last) return <p>No daily records for this symbol.</p>;
	const prices = bars.map((b) => b.close);
	return (
		<>
			<div className="price-line">
				<div className="price">
					{currency(last.close, data.currency)} {change(bars)}
				</div>
				<span className="data-pill">Adjusted close</span>
			</div>
			<div className="chart-meta">
				<small>As of {last.date} · Historical daily data</small>
				<fieldset className="ranges">
					<legend className="visually-hidden">Chart date range</legend>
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
				</fieldset>
			</div>
			<Chart bars={bars} key={range} />
			<section className="stats" aria-label="Selected period summary">
				{[
					["Period high", currency(Math.max(...prices), data.currency)],
					["Period low", currency(Math.min(...prices), data.currency)],
					["Latest volume", last.volume.toLocaleString("en-US")],
				].map(([label, value]) => (
					<div className="stat" key={label}>
						<small>{label}</small>
						<strong>{value}</strong>
					</div>
				))}
			</section>
			<details className="daily-details">
				<summary>Daily data <span>{bars.length} sessions</span></summary>
				<div className="records">
					<table>
						<caption className="visually-hidden">Daily price records</caption>
						<thead>
							<tr>
								<th scope="col">Date</th>
								<th scope="col">Adjusted close</th>
								<th scope="col">Volume</th>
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
		</>
	);
}
export default function Home() {
	const [active, select] = useState(symbols[0]);
	const [saved, save] = useState<string[]>([]);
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
	useEffect(() => {
		const sync = () => network(navigator.onLine);
		const shortcut = (e: KeyboardEvent) => {
			if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
				e.preventDefault();
				if (!learn.current?.open) dialog.current?.showModal();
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
			const isLight = localStorage.theme === "light";
			theme(isLight);
			document.documentElement.classList.toggle("light", isLight);
			save((localStorage.getItem(key) || "").split(",").filter(Boolean));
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
	const q = query.trim().toUpperCase();
	const matches = symbols.filter((s) =>
		`${s} ${names[s]}`.toUpperCase().includes(q),
	);
	if (!demo && /^\^?[A-Z0-9][A-Z0-9.&-]{0,29}$/.test(q) && !matches.includes(q))
		matches.push(q);
	return (
		<div className={light ? "shell light" : "shell"}>
			<main>
				<header className="topbar">
					<a className="brand" href="#overview" aria-label="AetherQuant AI home">
						<Logo size={27} strokeWidth={1.8} />
						<span>AetherQuant <b>AI</b></span>
					</a>
					<nav className="main-nav" aria-label="Main navigation">
						<a href="#overview">Overview</a>
						<a href="#markets">Markets</a>
						<a href="#watchlist">Watchlist</a>
					</nav>
					<div className="top-actions">
						<button
							type="button"
							className="find"
							aria-label="Search markets ⌘ K"
							aria-keyshortcuts="Meta+K Control+K"
							onClick={() => dialog.current?.showModal()}
						>
							<Search size={18} />
							<span>Search markets</span>
							<kbd>⌘ K</kbd>
						</button>
						<button
							type="button"
							className="icon-button"
							aria-label="Learn about this chart"
							onClick={() => learn.current?.showModal()}
						>
							<BookOpen size={19} />
						</button>
						<button
							type="button"
							className="icon-button"
							aria-label="Switch theme"
							onClick={() => {
								theme(!light);
								document.documentElement.classList.toggle("light", !light);
								try {
									localStorage.theme = light ? "dark" : "light";
								} catch {}
							}}
						>
							{light ? <Moon size={19} /> : <Sun size={19} />}
						</button>
					</div>
				</header>
				{!online && (
					<p className="network-notice" role="status">
						Offline <span>Network updates paused</span>
					</p>
				)}

				<section className="hero" id="overview" aria-labelledby="hero-title">
					<div className="hero-copy">
						<div className="eyebrow"><span className="status-dot" />{demo ? "AetherQuant · Demo mode" : "AetherQuant · Historical markets"}</div>
						<h1 id="hero-title">A clearer view<br />of the market.</h1>
						<p>Explore price history, compare the bigger picture, and learn what the numbers mean.</p>
						<div className="hero-actions">
							<button className="hero-cta" type="button" onClick={() => dialog.current?.showModal()}>
								Explore markets <ArrowRight size={17} />
							</button>
							<span className="hero-note">For learning, not financial advice</span>
						</div>
					</div>
					<div className="hero-art" aria-hidden="true">
						<div className="art-glow" />
						<div className="art-orbit art-orbit-one" />
						<div className="art-orbit art-orbit-two" />
						<div className="art-mark">{motion ? <Orbit /> : <Logo size={118} strokeWidth={0.8} />}</div>
						<div className="art-label"><span>THE MARKET,</span><strong>in perspective.</strong></div>
					</div>
				</section>

				<section className="market-strip section-block" id="markets" aria-labelledby="markets-title">
					<div className="section-heading strip-heading">
						<div><span className="eyebrow">Explore</span><h2 id="markets-title">Markets to know</h2></div>
						<span className="section-caption">Select a market to view its history</span>
					</div>
					<div className="ticker-grid">
						{symbols.slice(0, 4).map((s) => {
							const item = items[s];
							const bars = item?.bars.slice(-21);
							const last = bars?.at(-1);
							return (
								<button type="button" className="ticker-card" key={s} aria-pressed={s === active} onClick={() => pick(s)}>
									<span className="ticker-identity"><strong>{s}</strong><small>{names[s]}</small></span>
									{item && bars && last ? <span className="ticker-market"><span className="spark-wrap"><Chart small bars={bars} /></span><span className="ticker-value">{currency(last.close, item.currency)}<small>{change(bars)}</small></span></span> : <span className="ticker-loading">{item === null ? "Unavailable" : "Loading…"}</span>}
								</button>
							);
						})}
					</div>
				</section>

				<section className="workspace section-block" aria-labelledby="workspace-title">
					<div className="section-heading workspace-heading">
						<div><span className="eyebrow">Your market workspace</span><h2 id="workspace-title">Explore the details</h2></div>
						<span className="data-source">{demo ? "Illustrative data · Fictional companies" : "Daily history · May be delayed"}</span>
					</div>
					<div className="gridwrap">
						<article className="chart-card" id="market-chart">
							<div className="asset-heading">
								<div className="asset-title">
									<span className="symbol-mark"><Logo size={21} /></span>
									<div><h3>{active}</h3><small>{names[active] ?? "Price history"}</small></div>
								</div>
								<button
									type="button"
									className="icon-button bookmark-button"
									aria-label={chosen ? "Remove from watchlist" : "Add to watchlist"}
									aria-pressed={chosen}
									onClick={() => {
										const next = chosen ? saved.filter((s) => s !== active) : [active, ...saved];
										save(next);
										try { localStorage.setItem(key, next.join(",")); } catch {}
									}}
								>
									<Bookmark size={19} fill={chosen ? "currentColor" : "none"} />
								</button>
							</div>
							{data ? <Panel key={active} data={data} /> : data === null ? (
								<div className="state-card" role="alert"><strong>We couldn’t load this history.</strong><p>Check the symbol or try again in a moment.</p><button type="button" className="secondary-button" onClick={() => { fetched.current.clear(); refresh(retry + 1); }}>Retry <ArrowRight size={16} /></button></div>
							) : <div className="loading" role="status"><span className="loading-mark"><Logo size={20} /></span><span>Loading market history…</span></div>}
						</article>
						<aside className="watch-card" id="watchlist" aria-label="Markets and watchlist">
							<div className="watch-heading"><div><span className="eyebrow">Keep in view</span><h3>Market list</h3></div><span className="count-pill">{list ? saved.length : symbols.length}</span></div>
							<fieldset className="tabs">
								<legend className="visually-hidden">Market list view</legend>
								<button type="button" aria-pressed={!list} onClick={() => filter(false)}><Layers size={16} />Markets</button>
								<button type="button" aria-pressed={list} onClick={() => filter(true)}><Bookmark size={15} />Watchlist</button>
							</fieldset>
							{list && !saved.length && <div className="empty-watch"><Bookmark size={20} /><p>Your list starts here.</p><small>Bookmark a market to keep it close.</small></div>}
							<div className="asset-list">
								{(list ? saved : symbols).map((s) => {
									const item = items[s], bars = item?.bars.slice(-21), last = bars?.at(-1);
									return <button type="button" className="asset" key={s} aria-pressed={s === active} onClick={() => pick(s)}>
										<span className="asset-name"><strong>{s}</strong><small>{names[s]}</small></span>
										{item && bars && last ? <><Chart small bars={bars} /><span className="asset-value">{currency(last.close, item.currency)}<small>{change(bars)}</small></span></> : <span className="asset-pending">{item === null ? "Unavailable" : item ? "No records" : "Loading…"}</span>}
									</button>;
								})}
							</div>
							<p className="watch-footnote">Change over the last 21 sessions</p>
						</aside>
					</div>
				</section>

				<section className="context-section section-block" id="learning" aria-labelledby="context-title">
					<div className="section-heading"><div><span className="eyebrow">A better way to explore</span><h2 id="context-title">Context makes numbers useful.</h2></div><p>Take your time. Start with the history, then learn what you’re looking at.</p></div>
					<div className="feature-grid">
						<article className="feature-card feature-card-primary"><span className="feature-icon"><Layers size={19} /></span><div><h3>See the whole picture</h3><p>Compare daily closing prices across time ranges, with period highs, lows and volume in view.</p></div><a href="#market-chart" className="text-link">Explore the chart <ArrowRight size={16} /></a><div className="feature-decoration" aria-hidden="true"><span /><span /><span /><span /><span /></div></article>
						<article className="feature-card"><span className="feature-icon"><BookOpen size={19} /></span><div><h3>Learn as you go</h3><p>Get a plain-language introduction to adjusted prices, chart ranges and daily volume.</p></div><button type="button" className="text-link" onClick={() => learn.current?.showModal()}>Read the chart guide <ArrowRight size={16} /></button></article>
						<article className="feature-card"><span className="feature-icon"><Bookmark size={19} /></span><div><h3>Keep an eye on what matters</h3><p>Save symbols to a watchlist stored on this device, ready when you return.</p></div><a href="#watchlist" className="text-link">View your watchlist <ArrowRight size={16} /></a></article>
					</div>
				</section>

				<footer className="site-footer">
					<div className="footer-columns">
						<div className="footer-brand-column">
							<a className="footer-brand" href="#overview"><Logo size={21} /><span>AetherQuant <b>AI</b></span></a>
							<p>For education only · No financial advice</p>
          <DeviceProfile />
						</div>
						<nav className="footer-nav" aria-label="Footer navigation">
							<a href="#overview">Overview</a>
							<a href="#markets">Markets</a>
							<a href="#watchlist">Watchlist</a>
							<a href="#learning">Learn</a>
						</nav>
						<div className="footer-note">
							<small>{demo ? "Illustrative prices for fictional companies" : "Data may be delayed. The latest session may be incomplete."}</small>
						</div>
					</div>
				</footer>
			</main>
			<dialog ref={dialog} className="search-dialog" aria-label="Search symbols">
				<div className="dialog-heading"><div className="search-field"><Search size={19} /><input autoFocus placeholder="Company or symbol" aria-label="Company or symbol" value={query} onChange={(e) => search(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && matches[0]) pick(matches[0]); }} /></div><button type="button" className="icon-button" aria-label="Close search" onClick={() => dialog.current?.close()}><X size={19} /></button></div>
				<p className="dialog-hint">Search a company or enter a market symbol</p>
				<div className="search-results">{!matches.length && <p>No matches. Try another name.</p>}{matches.map((s) => <button type="button" key={s} className="result" onClick={() => pick(s)}><span className="result-mark"><Logo size={17} /></span><span><strong>{s}</strong><small>{names[s] ?? "Look up ticker"}</small></span><ArrowUpRight size={17} /></button>)}</div>
			</dialog>
			<dialog ref={learn} className="lesson-dialog" aria-label="Reading the chart">
				<div className="lesson-top"><span className="lesson-mark"><BookOpen size={20} /></span><button type="button" className="icon-button" aria-label="Close lesson" onClick={() => learn.current?.close()}><X size={19} /></button></div>
				<span className="eyebrow">A quick guide</span><h2>Reading the chart</h2>
				<p>Each point represents a daily close adjusted for events like stock splits. The percentage compares the first and last points shown.</p>
				<p>One week uses five sessions. One, three and six months use 21, 63 and 126 sessions. One year shows all available sessions from the year.</p>
				<p>Volume counts shares exchanged in a session. A busy day alone tells you nothing about the direction of the next move.</p>
				<div className="lesson-note">Historical information is educational and is not financial advice.</div>
			</dialog>
		</div>
	);
}
