import json
from datetime import date, timedelta
from unittest.mock import patch

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.services.analysis.technical import snapshot
from app.services.market_data.yahoo import Bar, History, Unavailable, clean


def sample(prices: list[int], volume: int = 100) -> History:
    return History(
        ticker="TEST",
        currency="USD",
        exchange=None,
        timezone=None,
        bars=[
            Bar(
                date=date(2024, 1, 1) + timedelta(days=i),
                open=p,
                high=p,
                low=p,
                close=p,
                volume=volume,
            )
            for i, p in enumerate(prices)
        ],
    )


@pytest.mark.parametrize("length", [1, 2, 5, 13, 14, 15, 19, 20, 26, 27, 28, 200])
def test_flat(length: int) -> None:
    result = snapshot(sample([42] * length, 0))
    json.dumps(result, allow_nan=False)
    assert result["sma_20"] == (42 if length >= 20 else None)
    assert result["vwap_14"] is None
    assert result["rsi_14"] is None
    assert result["max_drawdown_pct"] == 0


def test_known_values() -> None:
    result = snapshot(sample(list(range(1, 251))))
    assert all(value is not None for value in result.values())
    assert result["sma_200"] == 150.5
    assert result["vwap_14"] == 243.5
    assert result["rsi_14"] == 100
    assert result["obv"] == 24900
    mixed = snapshot(sample([100, 80, 90, 90]))
    assert mixed["max_drawdown_pct"] == pytest.approx(-20)
    assert mixed["period_change_pct"] == pytest.approx(-10)
    assert mixed["obv"] == 0


def test_clean() -> None:
    frame = pd.DataFrame(
        {
            "Open": [2] * 5,
            "High": [3, 1, 3, 3, 3],
            "Low": [1] * 5,
            "Close": [2, 2, float("nan"), 2, 3],
            "Volume": [1] * 5,
        },
        index=pd.to_datetime(
            ["2024-01-04", "2024-01-02", "2024-01-03", "2024-01-01", "2024-01-04"]
        ),
    )
    assert [(b.date.day, b.close) for b in clean(frame)] == [(1, 2), (4, 3)]


def test_api() -> None:
    with (
        TestClient(create_app(Settings(redis_url=""))) as client,
        patch("app.api.v1.market.fetch", return_value=sample([100, 90])) as fetch,
    ):
        root = "/api/v1/"
        assert client.get(root + "market/history/test?range=1M").status_code == 200
        result = client.get(root + "analysis/TEST?range=1M")
        assert result.json()["metrics"]["period_change_pct"] == pytest.approx(-10)
        fetch.assert_called_once_with("TEST", "1mo")
        assert client.get(root + "analysis/TEST?range=invalid").status_code == 422
        fetch.side_effect = Unavailable
        assert client.get(root + "analysis/OTHER").status_code == 503


def test_unsorted_bars_prevent_lookahead() -> None:
    ordered = sample([100, 102, 101, 105, 110, 108, 115, 120, 118, 125])
    shuffled = History(
        ticker="TEST",
        currency="USD",
        exchange=None,
        timezone=None,
        bars=list(reversed(ordered.bars)),
    )
    assert snapshot(shuffled) == snapshot(ordered)


def test_duplicate_dates_deduplicate_deterministically() -> None:
    ordered = sample([100, 110, 120])
    dup = Bar(
        date=ordered.bars[1].date,
        open=115,
        high=115,
        low=115,
        close=115,
        volume=100,
    )
    with_dup = History(
        ticker="TEST",
        currency="USD",
        exchange=None,
        timezone=None,
        bars=[ordered.bars[0], ordered.bars[1], dup, ordered.bars[2]],
    )
    expected = sample([100, 115, 120])
    assert snapshot(with_dup) == snapshot(expected)


def test_causal_prefix_invariance_no_lookahead_bias() -> None:
    prices = [100 + (i * 3) % 17 + i * 0.5 for i in range(60)]
    full = sample(prices)
    prefix_35 = History(
        ticker="TEST",
        currency="USD",
        exchange=None,
        timezone=None,
        bars=full.bars[:35],
    )
    first = snapshot(prefix_35)
    assert snapshot(prefix_35) == first
    shocked_full = sample(prices[:35] + [999999.0] * 25)
    assert (
        snapshot(
            History(
                ticker="TEST",
                currency="USD",
                exchange=None,
                timezone=None,
                bars=shocked_full.bars[:35],
            )
        )
        == first
    )


def test_extreme_price_jump_stays_json_safe() -> None:
    result = snapshot(sample([0.01, 10000.0, 0.01, 5000.0]))
    json.dumps(result, allow_nan=False)
    assert result["max_drawdown_pct"] is not None
    assert result["daily_volatility_pct"] is not None


def test_directory_and_nullable_facts() -> None:
    with (
        TestClient(create_app(Settings(redis_url=""))) as client,
        patch("app.services.market_data.reference.yf.Ticker") as ticker,
    ):
        url = "/api/v1/market/"
        assert client.get(url + "search?q=Microsft").json()[0]["symbol"] == "MSFT"
        assert {r["symbol"] for r in client.get(url + "search?q=Tata").json()} == {
            "TCS.NS",
            "TCS.BO",
        }
        ticker.return_value.get_info.return_value = {
            "longName": "Example",
            "marketCap": 123,
            "trailingPE": float("inf"),
            "returnOnEquity": 0,
        }
        data = client.get(url + "facts/example").json()
        assert data["market_cap"] == 123 and data["trailing_pe"] is None
        assert data["return_on_equity"] == 0 and data["year_low"] is None
        assert client.get(url + "facts/EXAMPLE").json() == data
        ticker.assert_called_once_with("EXAMPLE")
        ticker.return_value.get_info.side_effect = TimeoutError()
        assert client.get(url + "facts/OTHER").status_code == 503
