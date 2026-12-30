import { useState } from "react";
import type { History } from "../lib/market";
export const dateLabel = (d: string) =>
	new Date(d).toLocaleDateString("en-US", {
		month: "short",
		day: "numeric",
		timeZone: "UTC",
	});
export function Chart({
	bars,
	small = false,
}: {
	bars: History["bars"];
	small?: boolean;
}) {
	const [hover, set] = useState<number | null>(null);
	const values = bars.map((b) => b.close);
	const max = Math.max(...values),
		min = Math.min(...values);
	const x = (i: number) => (i * 1000) / Math.max(1, bars.length - 1);
	const y = (v: number) =>
		max === min ? 120 : 220 - (200 * (v - min)) / (max - min);
	const path = values
		.map((v, i) => `${i ? "L" : "M"}${x(i)} ${y(v)}`)
		.join(" ");
	const [cursor, pin] = useState<number | null>(null);
	const pinned = cursor === null ? null : Math.min(cursor, bars.length - 1);
	const index = hover ?? pinned;
	const point = index === null ? null : bars[index];
	return (
		<>
			<div
				className={small ? "spark" : "plot"}
				onPointerLeave={() => set(null)}
				onPointerMove={
					small
						? undefined
						: (e) => {
								const r = e.currentTarget.getBoundingClientRect();
								set(
									Math.max(
										0,
										Math.min(
											bars.length - 1,
											Math.round(
												((e.clientX - r.left) / r.width) * (bars.length - 1),
											),
										),
									),
								);
							}
				}
			>
				<svg
					aria-hidden="true"
					viewBox="0 0 1000 240"
					preserveAspectRatio="none"
				>
					{!small && (
						<>
							<defs>
								<linearGradient id="wash" x2="0" y2="1">
									<stop stopColor="currentColor" stopOpacity=".36" />
									<stop offset="1" stopColor="currentColor" stopOpacity="0" />
								</linearGradient>
							</defs>
							{[20, 70, 120, 170, 220].map((n) => (
								<path
									key={n}
									d={`M0 ${n}h1000`}
									stroke="var(--line)"
									strokeDasharray="5 6"
								/>
							))}
							<path
								d={`${path} L1000 240 H0Z`}
								fill="url(#wash)"
								style={{
									clipPath:
										index === null
											? undefined
											: `inset(0 ${100 - x(index) / 10}% 0 0)`,
								}}
							/>
						</>
					)}
					<path
						d={path}
						stroke="currentColor"
						fill="none"
						strokeWidth={small ? 1.6 : 2.7}
						vectorEffect="non-scaling-stroke"
						strokeLinejoin="round"
					/>
					{point && index !== null && (
						<path
							d={`M${x(index)} 0v240`}
							stroke="currentColor"
							strokeDasharray="4 3"
						/>
					)}
				</svg>
				{!small && (
					<>
						<div className="axis">
							{[0, 0.25, 0.5, 0.75, 1].map((p) => (
								<span key={p}>
									{(max - (max - min) * p).toLocaleString("en-US", {
										maximumFractionDigits: 2,
									})}
								</span>
							))}
						</div>
						<div className="dates">
							{[0, 0.33, 0.66, 1].map((p) => (
								<span key={p}>
									{dateLabel(bars[Math.round(p * (bars.length - 1))].date)}
								</span>
							))}
						</div>
						{point && index !== null && (
							<output
								style={{ left: Math.min(72, Math.max(0, x(index) / 10 - 13)) }}
							>
								{dateLabel(point.date)} · {point.close.toFixed(2)}
							</output>
						)}
					</>
				)}
			</div>
			{!small && bars.length > 1 && (
				<label className="history-scrubber">
					<span>Inspect date</span>
					<input
						type="range"
						min="0"
						max={bars.length - 1}
						value={pinned ?? bars.length - 1}
						aria-valuetext={dateLabel(bars[pinned ?? bars.length - 1].date)}
						onChange={(event) => pin(Number(event.target.value))}
					/>
					<output>{dateLabel(bars[pinned ?? bars.length - 1].date)}</output>
				</label>
			)}
		</>
	);
}
