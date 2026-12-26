export type Lesson = {
	title: string;
	body: string;
	questions: [string, string, string][];
	terms: Record<string, string>;
};
export const lessons: Lesson[] = [
	{
		title: "Read a market chart",
		body: "A share is a small ownership interest in a business. A ticker identifies a listing on an exchange. Read the chart axes before comparing two series. One point may represent a day, a week or a month. Adjusted closes account for events such as splits, so past prices can differ from the original quotes.",
		questions: [
			["What does a share represent?", "Part ownership", "A fixed repayment"],
			["Which axis usually shows dates?", "Horizontal", "Vertical"],
			["What can change adjusted prices?", "A stock split", "The chart theme"],
		],
		terms: {
			Share: "A unit of ownership in a company.",
			Ticker: "A short code identifying a listed instrument.",
			Exchange: "A venue where listed instruments change hands.",
			Index: "A measure of a defined group of instruments.",
			Session: "A period when an exchange is open.",
			Open: "The first recorded price in a session.",
			Close: "The final recorded price for a period.",
			"Adjusted close": "A close restated for events such as splits.",
			"Stock split":
				"A change in share count that preserves proportional ownership.",
			Dividend: "A distribution by a company to shareholders.",
		},
	},
	{
		title: "Smooth a noisy series",
		body: "A moving average summarizes a changing window. For closes of 10, 12 and 14, the three-point mean is 12. If the next close is 16, the window drops 10 and the mean becomes 14. An exponential average places more weight on recent data. Both describe the past and can lag a sudden change.",
		questions: [
			["Mean of 10, 12 and 14?", "12", "14"],
			["Which average weights newer points more?", "EMA", "SMA"],
			[
				"What happens as a three-point window advances?",
				"The oldest point drops out",
				"Every point stays",
			],
		],
		terms: {
			Mean: "Sum divided by the number of values.",
			Median:
				"Middle value after sorting, averaging the middle pair if needed.",
			Window: "The observations included in a calculation.",
			SMA: "Simple moving average with equal weights.",
			EMA: "Exponential moving average with decaying weights.",
			Lag: "Delay between a change and its appearance in a summary.",
			Trend: "General direction over a chosen period.",
			Noise: "Fluctuations that obscure an underlying pattern.",
			Outlier: "A value unusually far from the others.",
			Weight: "The influence assigned to one observation.",
		},
	},
	{
		title: "Separate momentum from volume",
		body: "Volume counts units exchanged. Momentum describes the size and direction of recent changes. RSI compares recent gains and losses on a zero-to-100 scale. MACD compares two exponential averages. Two indicators built from the same closes can tell similar stories without providing independent evidence.",
		questions: [
			["What counts units exchanged?", "Volume", "Momentum"],
			["Which measure uses a 0–100 scale?", "RSI", "MACD"],
			["Does heavy volume establish future direction?", "No", "Yes"],
		],
		terms: {
			Volume: "Units exchanged during the period.",
			Momentum: "Persistence or size of recent price changes.",
			RSI: "Relative strength index comparing smoothed gains and losses.",
			MACD: "Difference between shorter and longer exponential averages.",
			Histogram: "Bars depicting values or frequencies.",
			"Rate of change": "Percentage change relative to an earlier value.",
			VWAP: "Average price weighted by volume.",
			Range: "Difference between a high and a low.",
			Correlation: "How closely two series move together linearly.",
			Divergence: "Two series moving in different directions.",
		},
	},
	{
		title: "Understand drawdowns",
		body: "A fall from 100 to 80 is a 20% drawdown. A return from 80 to 100 requires a 25% increase because the starting value is smaller. Volatility describes how widely returns vary. Two series with identical endpoints can have very different paths and different maximum drawdowns.",
		questions: [
			["Drawdown from 100 to 80?", "20%", "25%"],
			["Increase from 80 to 100?", "25%", "20%"],
			["Can matching endpoints hide different paths?", "Yes", "No"],
		],
		terms: {
			Return: "Change relative to the starting value.",
			Peak: "Highest observation up to a point.",
			Trough: "A low point in a series.",
			Drawdown: "Decline from an earlier peak.",
			"Maximum drawdown": "Largest peak-to-subsequent-low decline.",
			Volatility: "Dispersion of returns.",
			"Standard deviation":
				"Typical spread around the mean in the original units.",
			Variance: "A measure based on squared deviations from the mean.",
			Percentile: "A value below which a given share of observations falls.",
			Recovery: "Return to an earlier peak after a decline.",
		},
	},
	{
		title: "Measure model error",
		body: "A baseline is a simple reference method. To evaluate tomorrow’s close historically, first try yesterday’s close as the estimate. Compare errors with a moving average on the same dates. MAE averages absolute misses. RMSE gives large misses more influence. A low historical error never guarantees future accuracy.",
		questions: [
			["What provides a reference for comparison?", "Baseline", "Target"],
			["Which metric emphasizes large misses?", "RMSE", "MAE"],
			[
				"When should the test target become visible?",
				"After estimation",
				"During fitting",
			],
		],
		terms: {
			Model: "A rule mapping inputs to estimates.",
			Feature: "An input used by a model.",
			Target: "The value a model tries to estimate.",
			Baseline: "Simple reference method.",
			Training: "Fitting a model on known examples.",
			Validation: "Comparing choices on held-out examples.",
			MAE: "Mean absolute error in target units.",
			RMSE: "Square root of mean squared error.",
			Residual: "Observed value minus estimated value.",
			Overfitting: "Learning details of a sample that fail to generalize.",
		},
	},
	{
		title: "Audit a historical experiment",
		body: "Imagine checking a weather model. First freeze its rules. Then move forward one day at a time, recording each estimate before revealing the observation. Using tomorrow’s weather to normalize today’s data would leak information. Repeatedly adjusting the model after seeing the test score also makes that score unreliable.",
		questions: [
			[
				"Which evaluation preserves time order?",
				"Walk-forward",
				"Random shuffle",
			],
			["Using future data during fitting is…", "Leakage", "Calibration"],
			[
				"What should stay untouched until final evaluation?",
				"Test set",
				"Training set",
			],
		],
		terms: {
			Backtest: "A historical replay of a fixed rule.",
			"Walk-forward":
				"Testing on later observations using only earlier information.",
			Leakage: "Unavailable future information entering a calculation.",
			"Test set": "Examples reserved for the final evaluation.",
			Horizon: "Time between an estimate and its target.",
			Calibration:
				"Agreement between claimed probabilities and observed frequencies.",
			Uncertainty: "How much remains unknown about an outcome.",
			Sample: "Observations selected for study.",
			Bias: "Systematic error in an estimate or selection.",
			Reproducibility:
				"Ability to obtain the same result using the documented inputs and method.",
		},
	},
];
