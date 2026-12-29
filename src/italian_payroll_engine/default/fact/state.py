"""Defaults of the fields of a state the caller builds or imports."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["STATE_DEFAULTS"]

STATE_DEFAULTS: Mapping[str, FieldDefault] = {
    "ImportedRatei.liquidated": absence_is_fact(
        "none of the imported ratei was paid by the previous provider"
    ),
    "ImportedRatei.weighted": requires_fact(
        "base_salary",
        "opening_balances.extra_month_windows.weighted",
        FactEnforcement.PENDING,
        "unknown hours of the imported ratei: they are paid at the hours of "
        "the run that pays the extra month, without a blocker",
    ),
    "ImportedRatei.insurer_ratei": requires_fact(
        "sickness",
        "opening_balances.extra_month_windows.insurer_ratei",
        FactEnforcement.REPORTED,
        "unknown part of the INPS and INAIL indemnities for the imported ratei: "
        "a CCNL that withholds it with the extra month withholds nothing, with "
        "the notice insurer_ratei_unknown",
    ),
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
    "PeriodState.termination": absence_is_fact(
        "a state the caller builds names no run that settled the TFR or paid "
        "the notice; the engine records the runs of a termination"
    ),
    "PeriodState.cash": absence_is_fact(
        "a state built by the caller starts from empty tax accounts; the "
        "opening state of a run is classified on PeriodInput"
    ),
}
