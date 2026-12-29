"""The longest probation of a fixed term (Autoscuole art. 41 c. 15)."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fixed_term.probation.rules import (
    longest_probation,
    probation_length_issue,
)
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, Permanent
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2026, 1, 1)
_SIX = FixedTerm(planned_months=6)
_LATE = EmploymentPeriod(_HIRED, probation_until=date(2026, 3, 1))


def _context(
    period: EmploymentPeriod | None = _LATE,
    contract: Permanent | FixedTerm = _SIX,
    ccnl_id: str = "autoscuole-unasca",
    month: int = 1,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl_id)),
            request=SimpleNamespace(
                period_id=PeriodId(2026, month),
                employment_period=period,
                contract_type=contract,
            ),
        ),
    )


@pytest.mark.parametrize(
    ("months", "divisor", "last"),
    [
        (6, 3, date(2026, 2, 28)),
        (3, 3, date(2026, 1, 31)),
        (4, 3, date(2026, 2, 10)),
        (5, 3, date(2026, 2, 20)),
        (1, 3, date(2026, 1, 10)),
        (1, 4, date(2026, 1, 8)),
    ],
)
def test_the_last_day(months: int, divisor: int, last: date) -> None:
    """Whole months by the calendar, the rest as days, a fraction as one day."""
    assert longest_probation(_HIRED, months, divisor) == last


def test_the_notice() -> None:
    """It names both dates and the law, and blocks nothing."""
    issue = probation_length_issue(_context())

    assert issue is not None
    assert (issue.code, issue.capability) == (
        "fixed_term_probation_too_long",
        "base_salary",
    )
    assert (issue.status, issue.cause, issue.blocks) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
        False,
    )
    assert issue.message == (
        "the probation stated to 2026-03-01 is longer than the CCNL allows for a "
        "term of 6 months, which ends it on 2026-02-28; the run reads the date "
        "stated. The law sets a shorter limit of its own (D.Lgs. 104/2022 art. 7 "
        "c. 2), which the run does not check"
    )
    assert issue.source is not None
    assert issue.source.page == "44"


@pytest.mark.parametrize(
    ("context", "noticed"),
    [
        (_context(month=3), True),
        (_context(month=4), False),
        (_context(EmploymentPeriod(_HIRED, probation_until=date(2026, 2, 28))), False),
        (_context(EmploymentPeriod(_HIRED)), False),
        (_context(None), False),
        (_context(contract=FixedTerm()), False),
        (_context(contract=Permanent()), False),
        (_context(ccnl_id="commercio-confcommercio"), False),
    ],
    ids=[
        "last-month",
        "over",
        "within",
        "end-unknown",
        "hire-unknown",
        "length-unknown",
        "permanent",
        "other-ccnl",
    ],
)
def test_when_it_is_noticed(context: RunContext, noticed: bool) -> None:
    """The months the probation lasts, with both facts stated."""
    assert (probation_length_issue(context) is not None) is noticed


def test_a_ccnl_without_work_rules() -> None:
    """Nothing to check."""
    context = _context()
    ccnl = context.contract.ccnl.model_copy(update={"work_rules": None})
    bare = SimpleNamespace(contract=SimpleNamespace(ccnl=ccnl), request=context.request)
    assert probation_length_issue(cast("RunContext", bare)) is None
