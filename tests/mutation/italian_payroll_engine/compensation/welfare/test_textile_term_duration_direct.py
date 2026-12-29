"""Direct fixed-term welfare duration boundaries for the textile clause."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.welfare.rules import _too_short
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def test_contract_duration_without_planned_months() -> None:
    """The exact service deadline distinguishes the day before, on and after."""
    clause = load_ccnl("tessile-smi").parameters.welfare_credit
    assert clause is not None
    assert clause.fixed_term_contract_duration is True
    started = date(2026, 1, 1)
    for end, short in (
        (date(2026, 6, 29), True),
        (date(2026, 6, 30), False),
        (date(2026, 7, 1), False),
    ):
        request = cast(
            "PeriodCalculationRequest",
            SimpleNamespace(
                contract_type=FixedTerm(term_ends_on=end),
                employment_period=EmploymentPeriod(started),
            ),
        )
        assert _too_short(request, clause, started) is short
