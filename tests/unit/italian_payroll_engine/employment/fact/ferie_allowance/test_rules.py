"""The notice of the unstated allowances of the year before."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.ferie_allowance.rules import (
    ferie_allowance_issue,
)
from italian_payroll_engine.employment.fact.services import fact_issues
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.builders import EMPLOYER_50

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(
    day: date,
    *,
    ccnl_id: str = "funzioni-locali-aran",
    level: str = "ISTRUTTORI",
    bucket: LeaveBucket = LeaveBucket.FERIE,
    total: Decimal | None = None,
) -> RunContext:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=day.year, month=day.month),
        payment_date=day.replace(day=27),
        ccnl_id=ccnl_id,
        level_code=level,
        employer=EMPLOYER_50,
        events=(LeaveTakenEvent(day, bucket, Decimal(1)),),
        prior_year_work_allowances=total,
    )
    return build_context(request, bundled_repository(), bundled_policies())


_JANUARY = date(2027, 1, 4)


def test_ferie_without_the_total_are_reported() -> None:
    """The notice names the input and leaves the pay of the month final."""
    ctx = _ctx(_JANUARY)
    issue = ferie_allowance_issue(ctx)
    assert issue is not None
    assert issue in fact_issues(ctx)
    assert issue.code == "prior_year_work_allowances_unknown"
    assert issue.capability == "leave"
    assert issue.fact == "prior_year_work_allowances"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.message == (
        "the ferie are paid with a share of the shift, external service and "
        "working conditions allowances of the year before: state "
        "PeriodFacts.prior_year_work_allowances, zero for none; this run "
        "pays no such share"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(date(2026, 12, 14)),
        _ctx(_JANUARY, bucket=LeaveBucket.EX_FESTIVITA),
        _ctx(_JANUARY, total=Decimal(0)),
        _ctx(_JANUARY, ccnl_id="metalmeccanico-federmeccanica", level="C3"),
    ],
    ids=["before-the-clause", "another-leave", "zero-stated", "no-clause"],
)
def test_no_notice_when_nothing_is_missing(ctx: RunContext) -> None:
    """Nothing to ask before 2027, without ferie, with a total or a clause."""
    assert ferie_allowance_issue(ctx) is None
