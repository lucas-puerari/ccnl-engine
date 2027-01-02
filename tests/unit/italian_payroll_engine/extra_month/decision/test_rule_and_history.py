"""Where a month threshold comes from, and the history a rateo may lack."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.decision.services import (
    _history_issue,
    _origin,
    accrual_rules,
)
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_the_origin_of_a_threshold() -> None:
    """A sourced clause is of the CCNL; a missing source, the engine default."""
    clause = present(load_ccnl("commercio-confcommercio").parameters.accrual_rule)
    sourced = clause.provenance
    assert sourced.status is not ProvenanceStatus.MISSING

    assert _origin(MonthAccrualRule(provenance=sourced)) == "ccnl"
    missing = RuleProvenance(status=ProvenanceStatus.MISSING)
    assert _origin(MonthAccrualRule(provenance=missing)) == "engine_default"
    assert _origin(MonthAccrualRule()) == "request"


def _accrual(kind: ExtraMonthKind, start: date) -> ExtraMonthAccrual:
    window = SimpleNamespace(start=start, end=date(2026, 12, 31))
    return cast("ExtraMonthAccrual", SimpleNamespace(kind=kind, window=window))


def _context(known_from: date | None, *recorded: ExtraMonthKind) -> RunContext:
    windows = tuple(SimpleNamespace(kind=k, payment_year=2026) for k in recorded)
    state = SimpleNamespace(
        extra_month_windows_known_from=known_from, extra_month_windows=windows
    )
    request = SimpleNamespace(opening_state=SimpleNamespace(accrual=state))
    return cast("RunContext", SimpleNamespace(request=request))


_13TH = ExtraMonthKind.THIRTEENTH
_ACCRUALS = (_accrual(_13TH, date(2026, 1, 1)),)


@pytest.mark.parametrize(
    "ctx",
    [
        _context(None),
        # A window that starts on the first known day is known in whole.
        _context(date(2026, 1, 1)),
        _context(date(2026, 3, 1), _13TH),
    ],
    ids=["all_known", "starts_on_the_day", "window_recorded"],
)
def test_a_known_history_raises_no_issue(ctx: RunContext) -> None:
    """Nothing to say."""
    assert _history_issue(ctx, _ACCRUALS) is None


def test_months_before_the_record_are_named() -> None:
    """They count as accruing, and the state is the fact to complete."""
    issue = _history_issue(_context(date(2026, 3, 1)), _ACCRUALS)

    assert issue is not None
    assert (issue.code, issue.fact, issue.status, issue.blocks) == (
        "extra_month_history_unknown",
        "opening_state",
        CalculationStatus.PROVISIONAL,
        False,
    )
    assert "the ratei of thirteenth" in issue.message
    assert "before 2026-03-01" in issue.message


def test_only_a_threshold_that_counted_a_partial_month_is_reported() -> None:
    """Of two sourced rules, only the one that weighed a part month is listed."""
    ccnl = load_ccnl("commercio-confcommercio")
    provenance = present(ccnl.parameters.accrual_rule).provenance
    assert provenance is not None
    window = AccrualWindow(date(2026, 1, 1), date(2026, 3, 16), date(2026, 12, 31))
    partial = ExtraMonthAccrual(
        _13TH,
        window,
        10,
        rule=MonthAccrualRule(rule="partial-month", provenance=provenance),
        partial_months=1,
    )
    whole = ExtraMonthAccrual(
        ExtraMonthKind.FOURTEENTH,
        window,
        10,
        rule=MonthAccrualRule(rule="whole-months", provenance=provenance),
    )
    ctx = SimpleNamespace(
        accrual=partial, settlements=(whole,), contract=SimpleNamespace(ccnl=ccnl)
    )

    assert accrual_rules(cast("RunContext", ctx)) == (("partial-month", provenance),)
