"""Defaults of the fields of a state the caller builds."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.default.models import absence_is_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ccnl_engine.default.models import FieldDefault

__all__ = ["STATE_DEFAULTS"]

STATE_DEFAULTS: Mapping[str, FieldDefault] = {
    "PeriodState.accrual": absence_is_fact(
        "a state built by the caller starts from empty accrual accounts; the "
        "opening state of a run is classified on PeriodInput"
    ),
    "PeriodState.history_known": absence_is_fact(
        "a state the caller builds states the history of the employment; the "
        "engine marks the closing state of a run opened without it"
    ),
    "PeriodState.uncomputed_runs": absence_is_fact(
        "a state the caller builds names no run left out of a year; the "
        "engine adds the runs a year calculation could not compute"
    ),
    "PeriodState.cash": absence_is_fact(
        "a state built by the caller starts from empty tax accounts; the "
        "opening state of a run is classified on PeriodInput"
    ),
}
