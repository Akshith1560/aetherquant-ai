"""V7.1 Section 12: execution guardrails.

AetherQuant AI is paper/simulated-only. These tests prove that any attempt to
execute outside ``ExecutionMode.PAPER`` is rejected before state changes, and
that the guardrail decorator blocks unauthorised modes.
"""

import pytest

from app.core.execution_guard import (
    ExecutionMode,
    LiveOrderBlocked,
    paper_only,
    require_paper,
)


def test_require_paper_accepts_paper_mode() -> None:
    require_paper(ExecutionMode.PAPER)
    require_paper("paper")


def test_require_paper_rejects_live_mode() -> None:
    with pytest.raises(LiveOrderBlocked):
        require_paper(ExecutionMode.LIVE)
    with pytest.raises(LiveOrderBlocked):
        require_paper("live")
    with pytest.raises(LiveOrderBlocked):
        require_paper("anything-else")


def test_paper_only_decorator_blocks_live() -> None:
    @paper_only
    def execute(*, mode, amount: str) -> str:
        mode_str = mode.value if hasattr(mode, "value") else str(mode)
        return f"executed {amount} in {mode_str}"

    assert execute(mode=ExecutionMode.PAPER, amount="100") == "executed 100 in paper"
    assert execute(mode="paper", amount="100") == "executed 100 in paper"

    with pytest.raises(LiveOrderBlocked):
        execute(mode=ExecutionMode.LIVE, amount="100")
    with pytest.raises(LiveOrderBlocked):
        execute(mode="live", amount="100")


def test_paper_only_decorator_requires_mode_keyword() -> None:
    @paper_only
    def execute(*, mode, amount: str) -> str:
        return amount

    with pytest.raises(TypeError):
        execute(amount="100")
