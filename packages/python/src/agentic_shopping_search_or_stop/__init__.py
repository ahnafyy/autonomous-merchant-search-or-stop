"""Recalled-search runtime and fixed-depth comparison for seller inspections."""

import json
from functools import cache
from importlib.resources import files

from autonomous_shopping_optimizer.pandora import (
    RecalledSearchHook,
    empirical_reservation_price,
    expected_improvement,
    pandora_decision,
    recalled_search_tool_schema,
    run_recalled_search_tool,
    scalarized_inspection_cost,
)

from .live import live_decision

__all__ = [
    "live_decision",
    "RecalledSearchHook",
    "empirical_reservation_price",
    "expected_improvement",
    "fixed_depth_action",
    "pandora_decision",
    "recalled_search_tool_schema",
    "run_recalled_search_tool",
    "scalarized_inspection_cost",
    "ucp_replay_action",
]

__version__ = "0.1.0"


def fixed_depth_action(*, inspected: int, depth: int, can_inspect: bool) -> str:
    """Return the fixed-cap action given a host-verified next inspection permit."""
    for name, value, minimum in (("inspected", inspected, 0), ("depth", depth, 1)):
        valid = isinstance(value, int) and not isinstance(value, bool)
        if not valid or not minimum <= value <= 2**53 - 1:
            raise ValueError(f"{name} must be a safe integer >= {minimum}")
    if not isinstance(can_inspect, bool):
        raise ValueError("can_inspect must be boolean")
    return "SEARCH" if can_inspect and inspected < depth else "STOP"


@cache
def _ucp_model():
    data = json.loads(files(__package__).joinpath("policy.json").read_text(encoding="utf-8"))
    states = {k: frozenset(map(tuple, v)) for k, v in data["scenarios"].items()}
    return data["width"], data["limit"], states


def ucp_replay_action(
    *, scenario: str, inspected: int, sellers: int, first_minor: int, best_minor: int,
    can_inspect: bool,
) -> str:
    """Replay one frozen UCP decision. Only revealed prices may enter this state."""
    width, limit, states = _ucp_model()
    if scenario not in states:
        raise ValueError("unknown UCP scenario")
    for value in (inspected, sellers, first_minor, best_minor):
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value < 2**53:
            raise ValueError("positive safe integers required")
    horizon = min(sellers, limit)
    if inspected > horizon or best_minor > first_minor or (
        inspected == 1 and best_minor != first_minor
    ):
        raise ValueError("inconsistent inspection history")
    if fixed_depth_action(inspected=inspected, depth=horizon, can_inspect=can_inspect) == "STOP":
        return "STOP"
    bucket = best_minor * 10000 // first_minor // width * width
    key = (inspected, sellers - inspected, horizon - inspected, bucket)
    return "SEARCH" if key in states[scenario] else "STOP"
