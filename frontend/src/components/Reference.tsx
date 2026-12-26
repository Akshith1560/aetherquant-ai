import { useEffect, useState } from "react";
import { z } from "zod";
import { api, demo } from "../lib/market";
const directory = z.array(z.object({ symbol: z.string(), name: z.string() }));
const facts = z.object({
	name: z.string(),
	sector: z.string().nullable(),
	market_cap: z.number().nullable(),
	currency: z.string().nullable(),
	trailing_pe: z.number().nullable(),
	return_on_equity: z.number().nullable(),
	year_low: z.number().nullable(),
	year_high: z.number().nullable(),
});
async function get(path: string, signal: AbortSignal): Promise<unknown> {
	const response = await fetch(
		api?.replace(/\/$/, "") + "/api/v1/market/" + path,
		{ signal: AbortSignal.any([signal, AbortSignal.timeout(15000)]) },
	);
	if (!response.ok) throw Error("Unavailable");
	return response.json();
}
export function useDirectory(query: string) {
	const [result, set] = useState<{
		query: string;
		entries: Record<string, string>;
	}>({ query: "", entries: {} });
	useEffect(() => {
		if (demo || query.length < 2 || query.length > 64) return;
		const controller = new AbortController();
		const timer = setTimeout(() => {
			get("search?q=" + encodeURIComponent(query), controller.signal)
				.then((data) => {
					if (!controller.signal.aborted)
						set({
							query,
							entries: Object.fromEntries(
								directory.parse(data).map((row) => [row.symbol, row.name]),
							),
						});
				})
				.catch(() => {});
		}, 250);
		return () => {
			clearTimeout(timer);
			controller.abort();
		};
	}, [query]);
	return result.query === query ? result.entries : {};
}
export function Company({ symbol }: { symbol: string }) {
	const [show, open] = useState(false);
	const [data, set] = useState<z.infer<typeof facts> | null>(null);
	const [failed, fail] = useState(false);
	useEffect(() => {
		if (!show || demo || data || failed) return;
		const controller = new AbortController();
		get("facts/" + encodeURIComponent(symbol), controller.signal)
			.then((x) => {
				if (!controller.signal.aborted) set(facts.parse(x));
			})
			.catch(() => {
				if (!controller.signal.aborted) fail(true);
			});
		return () => controller.abort();
	}, [show, symbol, data, failed]);
	if (demo) return null;
	const fmt = (n: number | null) =>
		n === null
			? "Unavailable"
			: n.toLocaleString("en-US", { maximumFractionDigits: 2 });
	return (
		<details className="lab" onToggle={(e) => open(e.currentTarget.open)}>
			<summary>Company facts</summary>
			{data ? (
				<>
					<p>
						{data.name} · {data.sector ?? "Sector unavailable"} ·{" "}
						{data.currency ?? "Currency unavailable"}
					</p>
					<table>
						<tbody>
							{[
								["Market capitalization", fmt(data.market_cap)],
								["Trailing price / earnings", fmt(data.trailing_pe)],
								[
									"Return on equity",
									data.return_on_equity === null
										? "Unavailable"
										: fmt(data.return_on_equity * 100) + "%",
								],
								["52-week low", fmt(data.year_low)],
								["52-week high", fmt(data.year_high)],
							].map(([label, value]) => (
								<tr key={label}>
									<th scope="row">{label}</th>
									<td>{value}</td>
								</tr>
							))}
						</tbody>
					</table>
					<p>
						Yahoo Finance snapshot. Reporting dates may differ from the selected
						chart range.
					</p>
				</>
			) : failed ? (
				<p role="status">
					Company facts unavailable.{" "}
					<button type="button" onClick={() => fail(false)}>
						Retry facts
					</button>
				</p>
			) : (
				<p>Loading company facts…</p>
			)}
		</details>
	);
}
