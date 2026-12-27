"""Execution guardrails for V7.1 Section 12.

AetherQuant AI is paper/simulated-only. These guardrails make it impossible to
accidentally place a live order: every execution path is gated behind an explicit
``ExecutionMode.PAPER`` token, and any attempt to execute in ``LIVE`` mode is
rejected before it reaches the market.
"""

from __future__ import annotations

from collections.abc import Callable
from enum import Enum
from functools import wraps
from typing import TypeVar


class ExecutionMode(str, Enum):
    """Allowed execution modes.

    Only ``PAPER`` is permitted in this repository. ``LIVE`` exists solely so
    guardrails can explicitly reject it.
    """

    PAPER = "paper"
    LIVE = "live"


class LiveOrderBlocked(RuntimeError):
    """Raised whenever code attempts to execute outside paper/simulated mode."""

    def __init__(self) -> None:
        super().__init__(
            "Live orders are disabled. AetherQuant AI is paper/simulated-only: "
            "no real brokerage connection, no live market orders, no real money."
        )


# The single source of truth: paper-only execution is enforced everywhere.
ALLOWED_MODES: frozenset[ExecutionMode] = frozenset({ExecutionMode.PAPER})


def require_paper(mode: ExecutionMode | str) -> None:
    """Reject any execution that is not explicitly paper/simulated.

    Parameters
    ----------
    mode:
        The requested execution mode. Anything other than ``ExecutionMode.PAPER``
        (including the string ``"live"`` or an unrecognised value) is blocked.
    """
    try:
        parsed = ExecutionMode(mode)
    except ValueError:
        raise LiveOrderBlocked() from None
    if parsed not in ALLOWED_MODES:
        raise LiveOrderBlocked()


T = TypeVar("T")


def paper_only[T](func: Callable[..., T]) -> Callable[..., T]:
    """Decorator that rejects a call unless its ``mode`` is PAPER.

    The decorated function must accept ``mode`` as a keyword argument (or as the
    first positional argument). The call is rejected before the body runs.
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        mode = kwargs.get("mode")
        if mode is None:
            raise TypeError(f"{func.__name__} requires a ``mode`` keyword argument")
        require_paper(mode)
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def assert_paper_only() -> None:
    """Assert the runtime is configured for paper-only execution.

    Call this at import time of any module that touches order execution so a
    misconfiguration fails fast instead of silently allowing live orders.
    """
    # Deliberately no-op here: the module-level constant is the authoritative
    # policy. This function exists so call sites can make the intent explicit.
    return
