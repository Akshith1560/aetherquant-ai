from math import isfinite

import pandas as pd
from ta import momentum, trend, volatility, volume

from app.services.market_data.yahoo import History

INDICATOR_KEYS: tuple[str, ...] = (
    "sma_5",
    "ema_5",
    "sma_10",
    "ema_10",
    "sma_20",
    "ema_20",
    "sma_50",
    "ema_50",
    "sma_100",
    "ema_100",
    "sma_200",
    "ema_200",
    "macd",
    "macd_signal",
    "macd_histogram",
    "bollinger_upper",
    "bollinger_lower",
    "bollinger_width",
    "stochastic_k",
    "stochastic_d",
    "roc_12",
    "williams_r",
    "cci_20",
    "vwap_14",
    "cmf_20",
    "obv",
    "ichimoku_conversion",
    "ichimoku_base",
    "rsi_14",
    "atr_14",
    "adx_14",
    "max_drawdown_pct",
    "daily_volatility_pct",
    "period_change_pct",
)


def snapshot(history: History) -> dict[str, float | None]:
    """Latest causal observations only. Missing warm-up periods remain null.

    Bars are sorted chronologically and deduplicated by date (keeping the
    latest record) before rolling calculations to prevent look-ahead bias
    from out-of-order inputs.
    """
    if not history.bars:
        return dict.fromkeys(INDICATOR_KEYS, None)

    ordered = sorted(history.bars, key=lambda b: b.date)
    deduped = list({b.date: b for b in ordered}.values())
    frame = pd.DataFrame([b.model_dump() for b in deduped])
    c, h, l, v = frame.close, frame.high, frame.low, frame.volume.astype(float)
    values: dict[str, float | None] = {}

    def put(name: str, series: pd.Series) -> None:
        value = float(series.iloc[-1])
        values[name] = value if isfinite(value) else None

    for n in (5, 10, 20, 50, 100, 200):
        put(f"sma_{n}", c.rolling(n).mean())
        put(f"ema_{n}", c.ewm(span=n, min_periods=n, adjust=False).mean())
    macd = trend.MACD(c)
    bands = volatility.BollingerBands(c)
    stoch = momentum.StochasticOscillator(h, l, c)
    for name, series in {
        "macd": macd.macd(),
        "macd_signal": macd.macd_signal(),
        "macd_histogram": macd.macd_diff(),
        "bollinger_upper": bands.bollinger_hband(),
        "bollinger_lower": bands.bollinger_lband(),
        "bollinger_width": bands.bollinger_wband(),
        "stochastic_k": stoch.stoch(),
        "stochastic_d": stoch.stoch_signal(),
        "roc_12": momentum.roc(c),
        "williams_r": momentum.williams_r(h, l, c),
        "cci_20": trend.cci(h, l, c),
        "vwap_14": volume.volume_weighted_average_price(h, l, c, v),
        "cmf_20": volume.chaikin_money_flow(h, l, c, v),
        "obv": (
            v * c.diff().map(lambda x: 1 if x > 0 else -1 if x < 0 else 0)
        ).cumsum(),
        "ichimoku_conversion": trend.ichimoku_conversion_line(h, l),
        "ichimoku_base": trend.ichimoku_base_line(h, l),
        "rsi_14": momentum.rsi(c, 14),
    }.items():
        put(name, series)
    if len(c) < 15 or c.tail(15).nunique() == 1:
        values["rsi_14"] = None
    values["atr_14"] = values["adx_14"] = None
    if len(c) >= 14:
        put("atr_14", volatility.average_true_range(h, l, c))
    if len(c) >= 28:
        put("adx_14", trend.adx(h, l, c))
    returns = c.pct_change().replace([float("inf"), float("-inf")], float("nan")).dropna()
    put("max_drawdown_pct", ((c / c.cummax() - 1) * 100).cummin())
    vol_val = float(returns.std() * 100) if len(returns) > 1 else None
    values["daily_volatility_pct"] = (
        vol_val if vol_val is not None and isfinite(vol_val) else None
    )
    if len(c) > 1 and c.iloc[0] > 0:
        pct = float((c.iloc[-1] / c.iloc[0] - 1) * 100)
        values["period_change_pct"] = pct if isfinite(pct) else None
    else:
        values["period_change_pct"] = None
    return values
