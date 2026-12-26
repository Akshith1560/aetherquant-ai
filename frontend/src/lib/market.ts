import { z } from "zod";
export const api = z
	.url()
	.optional()
	.parse(process.env.NEXT_PUBLIC_API_URL || undefined);
export const demo =
	z
		.enum(["true", "false"])
		.parse(process.env.NEXT_PUBLIC_DEMO_MODE ?? (api ? "false" : "true")) ===
	"true";
if (!demo && !api) throw Error("Set NEXT_PUBLIC_API_URL for provider mode");
export const names: Record<string, string> = demo
	? {
			AERO: "Aero Systems",
			NOVA: "Nova Energy",
			ATLS: "Atlas Labs",
			LUMA: "Luma Digital",
			ORBT: "Orbit Networks",
			VYRA: "Vyra Motors",
		}
	: {
			AAPL: "Apple",
			MSFT: "Microsoft",
			NVDA: "NVIDIA",
			"TCS.NS": "Tata Consultancy Services",
			"^NSEI": "NIFTY 50",
			"^GSPC": "S&P 500",
		};
export const symbols = Object.keys(names);
const schema = z.object({
	currency: z.string().length(3).nullable(),
	bars: z.array(
		z.object({
			date: z.iso.date(),
			close: z.number().positive(),
			volume: z.number().nonnegative(),
		}),
	),
});
export type History = z.infer<typeof schema>;
export async function load(
	symbol: string,
	signal: AbortSignal,
): Promise<History> {
	if (demo) {
		const i = symbols.indexOf(symbol);
		if (i < 0) throw Error("Unknown demo symbol");
		let seed = i + 17,
			close = 126 + i * 26;
		const bars = [];
		for (let day = 0; day < 365; day++) {
			const d = new Date(Date.UTC(2024, 0, 1 + day));
			if ([0, 6].includes(d.getUTCDay())) continue;
			seed = (seed * 16807) % 2147483647;
			close *= 1 + (seed / 2147483647 - 0.47) * 0.042;
			bars.push({
				date: d.toISOString().slice(0, 10),
				close: +close.toFixed(2),
				volume: 1000000 + (seed % 8000000),
			});
		}
		return { currency: "USD", bars };
	}
	const res = await fetch(
		api?.replace(/\/$/, "") +
			"/api/v1/market/history/" +
			encodeURIComponent(symbol) +
			"?range=1Y",
		{ signal: AbortSignal.any([signal, AbortSignal.timeout(20000)]) },
	);
	if (!res.ok) throw Error("History unavailable");
	return schema.parse(await res.json());
}
