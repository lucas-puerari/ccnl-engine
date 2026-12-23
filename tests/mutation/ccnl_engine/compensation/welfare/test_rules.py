"""The January notice of the welfare of the year (Autoscuole art. 51)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.welfare.rules import welfare_issue
from ccnl_engine.decision.models import CalculationStatus, IssueCause
from ccnl_engine.events import WelfareEvent
from ccnl_engine.inputs import EmploymentPeriod, FixedTerm, Permanent
from ccnl_engine.run.models import RunKind
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

_HIRED = EmploymentPeriod(date(2025, 6, 1))


def _context(
    period: EmploymentPeriod | None = _HIRED,
    contract: Permanent | FixedTerm | None = None,
    ccnl_id: str = "autoscuole-unasca",
    month: tuple[int, int] = (2026, 1),
    kind: RunKind = RunKind.REGULAR,
    given: tuple[str, ...] = (),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl_id)),
            run_kind=kind,
            request=SimpleNamespace(
                period_id=PeriodId(*month),
                employment_period=period,
                contract_type=contract or Permanent(),
                events=tuple(
                    WelfareEvent(date(2026, 1, 9), Decimal(amount)) for amount in given
                ),
            ),
        ),
    )


def test_the_notice() -> None:
    """It names the value and the year and blocks nothing."""
    issue = welfare_issue(_context())

    assert issue is not None
    assert (issue.code, issue.capability) == ("welfare_credit_due", "welfare")
    assert (issue.status, issue.cause, issue.blocks) == (
        CalculationStatus.FINAL,
        IssueCause.CONDITION,
        False,
    )
    assert issue.message == (
        "the CCNL has the employer make 200.00 euro of welfare available for "
        "2026, once the probation is over: it is no sum of the payslip and the "
        "run posts nothing; state the benefits given as WelfareEvent"
    )
    assert issue.source is not None
    assert issue.source.page == "60"


@pytest.mark.parametrize(
    ("context", "due"),
    [
        (_context(EmploymentPeriod(date(2026, 1, 1))), True),
        (_context(EmploymentPeriod(date(2026, 1, 2))), False),
        (_context(None), True),
        (_context(month=(2026, 2)), False),
        (_context(month=(2021, 1)), False),
        (_context(kind=RunKind.THIRTEENTH), False),
        (_context(ccnl_id="commercio-confcommercio"), False),
        (_context(given=("100", "99.99")), True),
        (_context(given=("100", "100")), False),
    ],
    ids=[
        "hired-1-january",
        "hired-2-january",
        "hire-unknown",
        "february",
        "before-2022",
        "thirteenth",
        "other-ccnl",
        "less-given",
        "given",
    ],
)
def test_when_it_is_due(context: RunContext, due: bool) -> None:
    """The regular January run of a worker in service, until it is given."""
    assert (welfare_issue(context) is not None) is due


@pytest.mark.parametrize(
    ("contract", "ended", "due"),
    [
        (FixedTerm(term_ends_on=date(2026, 3, 31)), None, True),
        (FixedTerm(term_ends_on=date(2026, 3, 30)), None, False),
        (FixedTerm(planned_months=10), None, True),
        (FixedTerm(planned_months=9), None, False),
        (FixedTerm(), None, True),
        (FixedTerm(term_ends_on=date(2026, 12, 31)), date(2026, 1, 31), False),
        (Permanent(), date(2026, 1, 31), True),
    ],
    ids=[
        "to-31-march",
        "to-30-march",
        "ten-months",
        "nine-months",
        "end-unknown",
        "ended-early",
        "permanent",
    ],
)
def test_a_fixed_term_needs_three_months_of_the_year(
    contract: Permanent | FixedTerm, ended: date | None, due: bool
) -> None:
    """Hired on 1 June 2025: ten months end on 31 March, nine on 28 February."""
    period = EmploymentPeriod(date(2025, 6, 1), ended)
    assert (welfare_issue(_context(period, contract)) is not None) is due


def test_a_fixed_term_without_a_hire_date() -> None:
    """An unknown hire leaves the length unknown: the notice stands."""
    assert welfare_issue(_context(None, FixedTerm(planned_months=1))) is not None
