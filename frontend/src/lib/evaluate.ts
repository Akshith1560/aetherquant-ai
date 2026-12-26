/** Historical one-step errors. Every fit uses a strict prefix of the series. */
export function replay(values: number[], window: number) {
	if (!Number.isInteger(window) || window < 2)
		throw new RangeError("At least two observations required");
	return values.slice(window).map((actual, index) => {
		const past = values.slice(index, index + window);
		const mean = past.reduce((a, b) => a + b, 0) / window;
		const center = (window - 1) / 2;
		const slope =
			past.reduce((sum, y, x) => sum + (x - center) * (y - mean), 0) /
			((window * (window * window - 1)) / 12);
		return {
			actual,
			previous: past[window - 1],
			mean,
			line: mean + slope * (window - center),
		};
	});
}
export function errors(differences: number[]) {
	const n = differences.length;
	if (!n) return null;
	return {
		mae: differences.reduce((sum, v) => sum + Math.abs(v), 0) / n,
		rmse: Math.sqrt(differences.reduce((sum, v) => sum + v * v, 0) / n),
	};
}
