"""SMI sales representatives, 2022 PDF pp. 203-206 and renewal PDF p. 37.

The 2027 category 1 national salary is EUR 2,156.91. Art. 5 pays 6%
from January 1, or EUR 129.41 a month for cash liability. Art. 3 grants
4 x 8 = 32 former-holiday hours and 7 x 8 = 56 reduction hours.
Art. 11 adds the prior twelve monthly liquidations' average to vacation pay:
EUR 216.25 a month produces EUR 10 for one day (216.25 / 21.625).
Only successful deals earn commissions, including indirect deals and deals
completed after employment ends; each paid amount is a caller-known event.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.event.facade import BonusEvent, LeaveTakenEvent
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    Permanent,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _employment(*, cash: bool = False) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="VP1",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
        roles=frozenset(
            {"sales_rep", "sales_rep_cash_handler"} if cash else {"sales_rep"}
        ),
        seniority=new_hire(2027),
        tfr_fund=no_tfr_fund(2027),
        tfr_treasury_fund=False,
    )


def _run(
    *events: BonusEvent | LeaveTakenEvent,
    average: Decimal | None = None,
    period: EmploymentPeriod | None = None,
) -> PeriodResult:
    worker = _employment()
    if period is not None:
        worker = replace(worker, employment_period=period)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2027, month=3),
            payment_date=date(2027, 3, 27),
            employment=worker,
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=events,
                commission=None
                if average is None
                else CommissionFacts(twelve_month_average=average),
            ),
        )
    )


def _paid(result: PeriodResult, kind: str) -> Decimal:
    return sum(
        (item.amount for item in result.pay_items if item.kind == kind), Decimal(0)
    )


@pytest.mark.parametrize(
    ("year", "level", "salary", "cash"),
    [
        (2026, "VP1", "2103.15", "126.19"),
        (2026, "VP2", "1982.67", "118.96"),
        (2027, "VP1", "2156.91", "129.41"),
        (2027, "VP2", "2033.07", "121.98"),
    ],
)
def test_sales_minimums_in_both_years(
    year: int, level: str, salary: str, cash: str
) -> None:
    """Renewal p. 37 sets the January ERN and art. 5 pays 6% on it."""
    worker = replace(
        _employment(),
        level_code=level,
        seniority=new_hire(year),
        tfr_fund=no_tfr_fund(year),
    )
    plain = regular_period(employment=worker, year=year, month=3)
    handler = replace(worker, roles=frozenset({"sales_rep", "sales_rep_cash_handler"}))
    paid = regular_period(employment=handler, year=year, month=3)
    assert plain.period_gross == Decimal(salary)
    assert paid.period_gross - plain.period_gross == Decimal(cash)


def test_sales_representative_rest_days() -> None:
    """2022 p. 203: four eight-hour rests and seven reduction days per year."""
    balances = regular_period(
        employment=_employment(), year=2027, month=3
    ).closing_state.accrual.leave.balances
    hours = {balance.bucket: balance.accrued_twelfths for balance in balances}
    assert hours[LeaveBucket.EX_FESTIVITA] == Decimal(32)
    assert hours[LeaveBucket.ROL] == Decimal(56)


def test_sales_representative_cash_allowance() -> None:
    """2022 p. 204, renewal p. 37: 2156.91 x 6% = EUR 129.41."""
    paid = regular_period(employment=_employment(cash=True), year=2027, month=3)
    plain = regular_period(employment=_employment(), year=2027, month=3)
    assert paid.period_gross - plain.period_gross == Decimal("129.41")


def test_vacation_commission_average() -> None:
    """2022 p. 206: twelve EUR 216.25 liquidations, one day earns EUR 10."""
    day = LeaveTakenEvent(date(2027, 3, 9), LeaveBucket.FERIE, Decimal(1))
    assert _run(day, average=Decimal("216.25")).period_gross - _run(
        day, average=Decimal(0)
    ).period_gross == Decimal(10)


def test_successful_indirect_and_late_deals() -> None:
    """2022 p. 206: EUR 150 indirect plus EUR 75 late successful deals."""
    indirect = BonusEvent(date(2027, 3, 10), Decimal(150), kind="commission")
    late = BonusEvent(date(2027, 3, 20), Decimal(75), kind="commission")
    ended = EmploymentPeriod(
        date(2027, 1, 1),
        date(2027, 3, 15),
        ended_by=TerminationCause.DISMISSAL,
        just_cause=False,
    )
    assert _paid(_run(indirect, late, period=ended), "commission_earning") == Decimal(
        225
    )
    assert _paid(_run(), "commission_earning") == Decimal(0)
