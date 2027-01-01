"""The settlement of the 1% that lacks what other employers withheld."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.additional_ivs.services import (
    FACT,
    UNKNOWN_CODE,
    additional_ivs_issue,
)
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(
    month: int,
    *,
    withheld: int | None = None,
    period: EmploymentPeriod | None = None,
) -> RunContext:
    history = InpsBaseYtd(
        2026,
        other_employers=Decimal(50000),
        other_employers_additional_ivs=None if withheld is None else Decimal(withheld),
    )
    accrual = EmploymentAccrualState(inps_bases=(history,))
    return run_context(
        month=month,
        opening_state=PeriodState(accrual=accrual),
        employment_period=period,
    )


@pytest.mark.parametrize(
    ("month", "period"),
    [
        (12, None),
        (3, EmploymentPeriod(date(2025, 1, 1), date(2026, 3, 31))),
    ],
    ids=["december", "month-of-the-end"],
)
def test_a_settlement_asks_for_the_1_percent_of_the_other_employers(
    month: int, period: EmploymentPeriod | None
) -> None:
    """Their base of 50,000 is imported, the 1% they withheld on it is not."""
    ctx = _ctx(month, period=period)

    issue = additional_ivs_issue(ctx)

    assert issue is not None
    assert issue.code == UNKNOWN_CODE
    assert issue.capability == "inps_employee"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == FACT == "other_employers_additional_ivs"
    assert issue.message == (
        "the run settles the additional 1% IVS of 2026 (D.L. 384/1992 art. "
        "3-ter) on a base of other employers of 50000, but the 1% they "
        "withheld on it is not stated "
        "(InpsBaseYtd.other_employers_additional_ivs); the settlement shown "
        "deducts nothing for it"
    )
    inps = ctx.contract.year_rules.inps
    assert inps is not None
    assert inps.employee_additional is not None
    assert inps.employee_additional.provenance is not None
    assert issue.source == inps.employee_additional.provenance.location


@pytest.mark.parametrize(
    ("month", "withheld"),
    [(3, None), (12, 0)],
    ids=["a-run-that-does-not-settle", "a-stated-zero"],
)
def test_nothing_is_asked_when_the_run_needs_no_fact(
    month: int, withheld: int | None
) -> None:
    """March leaves the year open; zero is a statement."""
    assert additional_ivs_issue(_ctx(month, withheld=withheld)) is None
