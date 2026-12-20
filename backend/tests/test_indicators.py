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
