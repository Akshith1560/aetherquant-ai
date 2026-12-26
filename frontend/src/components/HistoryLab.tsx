import { useState } from "react";
import { errors, replay } from "../lib/evaluate";
import { demo, type History } from "../lib/market";
const methods = {
	previous: "Previous close",
	mean: "Rolling mean",
	line: "Linear trend",
};
export function HistoryLab({
	bars,
	symbol,
	currency,
}: {
	bars: History["bars"];
	symbol: string;
	currency: string | null;
}) {
	const [size, resize] = useState(5);
	const replayed = replay(
		bars.map((b) => b.close),
		size,
	);
	const csv = [
		"source,date,adjusted_close,volume",
		...bars.map((b) =>
			[demo ? "fictional" : "yahoo", b.date, b.close, b.volume].join(","),
		),
	].join("\r\n");
	return (
		<>
			<a
				download={(demo ? "demo-" : "history-") + symbol + ".csv"}
				className="export"
				href={"data:text/csv;charset=utf-8," + encodeURIComponent(csv)}
			>
				Download selected history · CSV
			</a>
			<details className="lab">
				<summary>Model lab · Historical errors</summary>
				<p>
					For each past session, hide its price and estimate it from earlier
					closes. Compare the last known close, a simple average and a straight
					line fitted to the same window.
				</p>
				<label>
					Earlier sessions{" "}
					<select value={size} onChange={(e) => resize(Number(e.target.value))}>
						{[3, 5, 10, 20].map((n) => (
							<option key={n}>{n}</option>
						))}
					</select>
				</label>
				{replayed.length ? (
					<>
						<small>
							{replayed.length} held-out observations ·{" "}
							{currency ?? "price units"}
						</small>
						<table>
							<thead>
								<tr>
									<th>Method</th>
									<th>MAE</th>
									<th>RMSE</th>
								</tr>
							</thead>
							<tbody>
								{(Object.keys(methods) as (keyof typeof methods)[]).map((k) => {
									const score = errors(
										replayed.map((row) => row.actual - row[k]),
									);
									return (
										score && (
											<tr key={k}>
												<td>{methods[k]}</td>
												<td>{score.mae.toFixed(2)}</td>
												<td>{score.rmse.toFixed(2)}</td>
											</tr>
										)
									);
								})}
							</tbody>
						</table>
						<p>
							MAE is the average absolute miss. RMSE gives larger misses more
							weight. These errors describe the selected history only. Adjusted
							prices can be revised later.
						</p>
					</>
				) : (
					<p>Choose a longer chart range or shorter window.</p>
				)}
			</details>
		</>
	);
}
