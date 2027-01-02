"""Pay and contractual fund outcomes assessed once for a run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION, AbsenceEvent
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.period.context.outcome.services import (
    _fund_context,
    _inps_pay,
    _without_pay,
    with_outcomes,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_MARCH_PAY = Decimal("1359.32")  # Portieri A3, art. 114, Table A for 2026.
_PORTIERI = PeriodCalculationRequest(
    employer=EmployerProfile(headcount=Headcount(1)),
    period_id=PeriodId(2026, 3),
    payment_date=date(2026, 3, 31),
    ccnl_id="portieri-fabbricati-confedilizia",
    level_code="A3",
    category=WorkerCategory.OPERAIO,
    holidays_as_permit=("03-19",),
)
_LAST_MONTH = EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31))
_FULL_DEDUCTION = AbsenceEvent(
    date(2026, 3, 10), Decimal(1), _MARCH_PAY, no_pay_due=False, suspends_accrual=False
)
_COMMERCIO = PeriodCalculationRequest(
    employer=EmployerProfile(
        headcount=Headcount(20), contractual_funds=frozenset({"fondo_est", "ebt"})
    ),
    period_id=PeriodId(2026, 2),
    payment_date=date(2026, 2, 27),
    ccnl_id="commercio-confcommercio",
    level_code="4",
    full_time_week_days=5,
)
_AGRICOLTURA = PeriodCalculationRequest(
    employer=EmployerProfile(
        headcount=Headcount(10),
        subsector="agricoli",
        provincial_pay_element=False,
        contractual_funds=frozenset(),
    ),
    period_id=PeriodId(2026, 3),
    payment_date=date(2026, 3, 27),
    ccnl_id="operai-agricoli-florovivaisti",
    level_code="Area3",
    category=WorkerCategory.OPERAIO,
    events=(BonusEvent(date(2026, 3, 10), Decimal("0.37")),),
)


def _context(request: PeriodCalculationRequest) -> RunContext:
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("period", "without_pay"),
    [
        pytest.param(_PORTIERI, False, id="no-unpaid-event"),
        pytest.param(
            replace(_PORTIERI, events=(_FULL_DEDUCTION,)), True, id="zero-pay"
        ),
        pytest.param(
            replace(
                _PORTIERI,
                events=(
                    replace(_FULL_DEDUCTION, hourly_rate=_MARCH_PAY - Decimal("0.50")),
                ),
            ),
            False,
            id="fifty-cents-left",
        ),
        pytest.param(
            replace(
                _PORTIERI, employment_period=_LAST_MONTH, events=(_FULL_DEDUCTION,)
            ),
            False,
            id="regular-run-with-ratei-to-settle",
        ),
        pytest.param(
            replace(
                _PORTIERI,
                employment_period=_LAST_MONTH,
                run=PayrollRun(RunKind.TERMINATION, 3, 2026),
                extra_month_settlements=(),
                events=(_FULL_DEDUCTION,),
            ),
            False,
            id="termination-run-without-settlements",
        ),
    ],
)
def test_only_a_regular_run_with_all_pay_deducted_is_without_pay(
    period: PeriodCalculationRequest, *, without_pay: bool
) -> None:
    """Ordinary pay less a stated deduction must reach zero, without ratei due."""
    assert _without_pay(_context(period)) is without_pay


def test_a_sunday_holiday_quota_keeps_the_run_from_being_without_pay() -> None:
    """The absence deducts all 2,742.34; BCC art. 114 still pays the 25 April quota."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2027, 4),
        payment_date=date(2027, 4, 27),
        ccnl_id="bcc-credito-cooperativo",
        level_code="3AP1",
        events=(
            AbsenceEvent(
                date(2027, 4, 8),
                Decimal(1),
                Decimal("2742.34"),
                no_pay_due=False,
                suspends_accrual=False,
            ),
        ),
    )

    assert _without_pay(_context(request)) is False


def test_the_fund_context_has_the_pay_of_a_month_not_worked() -> None:
    """The idle proration zeroes the pay chain, not just the employee share."""
    fund_context = _fund_context(_context(_PORTIERI))

    assert not fund_context.proration.posts_pay
    assert fund_context.chain.base == Decimal(0)


@pytest.mark.parametrize(
    ("period", "base"),
    [
        pytest.param(_COMMERCIO, Decimal(0), id="no-fund-reads-inps-pay"),
        pytest.param(
            _AGRICOLTURA,
            Decimal("991.85") + Decimal("38.15") + Decimal("0.37"),
            id="pay-with-holiday-and-bonus-but-not-the-eban-element",
        ),
    ],
)
def test_inps_pay_counts_events_but_not_fund_postings(
    period: PeriodCalculationRequest, base: Decimal
) -> None:
    """Area3: March holiday pays 991.85 / 26 = 38.15; art. 50's €13 is excluded."""
    context = _context(period)

    assert _inps_pay(context) == base
    assert context.inps_pay == base


@pytest.mark.parametrize(
    ("events", "shares"),
    [
        pytest.param((), {"er": Decimal(13), "emp": Decimal(2)}, id="worked-month"),
        pytest.param(
            (
                AbsenceEvent(
                    date(2026, 2, 1),
                    Decimal(160),
                    end_date=date(2026, 2, 28),
                    no_pay_due=True,
                    suspends_accrual=True,
                    reason=DISCIPLINARY_SUSPENSION,
                ),
            ),
            {"er": Decimal(13)},
            id="disciplinary-suspension-with-no-pay",
        ),
        pytest.param(
            (
                AbsenceEvent(
                    date(2026, 2, 2),
                    Decimal(160),
                    end_date=date(2026, 2, 28),
                    no_pay_due=True,
                    suspends_accrual=True,
                ),
            ),
            {},
            id="unpaid-leave-omitting-the-first-sunday",
        ),
    ],
)
def test_fondo_est_shares_follow_the_kind_of_month_without_work(
    events: tuple[AbsenceEvent, ...], shares: dict[str, Decimal]
) -> None:
    """Commercio: €13 and €2; art. 3 suspends both for unpaid leave, not misconduct."""
    context = _context(replace(_COMMERCIO, events=events))
    assessed = with_outcomes(replace(context, funds=None))

    assert assessed.funds is not None
    assert {
        suffix: item.amount
        for item in assessed.funds.settlement.items
        if item.item_id.startswith("fondo_est_")
        and (suffix := item.item_id.rsplit("_", 1)[-1]) in {"er", "emp"}
    } == shares
