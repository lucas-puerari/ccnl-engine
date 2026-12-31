"""Hand sums for injury dates, waiting days and the contractual top-up."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.insurer.services import injury_rates
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.reference.rules import on_prior_net_pay
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.rules import InsuredPay


def _clause(agreement: str) -> InjuryRules:
    """Load the agreement.

    Returns:
        The ordinary injury provision.
    """
    work = load_ccnl(agreement).work_rules
    assert work is not None
    assert work.insured_absence is not None
    clause = work.insured_absence.injury
    assert clause is not None
    return clause


def _pay(monthly: int, divisor: int, *, extra: int = 0) -> MonthPay:
    """Build ordinary pay.

    Returns:
        A month with a known daily quota and a 10% employee rate.
    """
    method = DailyDivisorMethod.BY_26 if divisor == 26 else DailyDivisorMethod.BY_30
    return MonthPay(
        MonthlyPayChain(Decimal(monthly), Decimal(0), ()),
        DailyQuota(method, Decimal(divisor)),
        extra,
        Decimal("0.10"),
    )


def _day(clause: InjuryRules, pay: MonthPay, on: date, day: int) -> InsuredPay:
    """Count the injury date as day one.

    Returns:
        The amounts due on the selected day.
    """
    when = on + timedelta(days=day - 1)
    rates = injury_rates(load_insured_absence_rates().injury, clause)
    return injury_pay(when, when, on, pay, Decimal(200), Decimal(40), rates, clause)


@pytest.mark.census("sistemazioni-idraulico-forestali-impiegati")
@pytest.mark.parametrize(
    ("day", "deduction", "waiting", "insurer", "top_up"),
    [
        (1, 0, 0, 0, 0),
        (2, 120, 120, 0, 0),
        (3, 120, 120, 0, 0),
        (4, 120, 0, 112, 28),
        (91, 120, 0, 140, 0),
    ],
)
def test_forest_clerk_enpaia(
    day: int, deduction: int, waiting: int, insurer: int, top_up: int
) -> None:
    """EUR 3120/26 = 120; with two extra-month twelfths, ENPAIA basis is 140."""
    r = _day(
        _clause("sistemazioni-idraulico-forestali-impiegati"),
        _pay(3120, 26, extra=2),
        date(2026, 3, 3),
        day,
    )
    assert r.deduction == Decimal(deduction)
    assert r.carenza == Decimal(waiting)
    assert r.indemnity == Decimal(insurer)
    assert r.integration == Decimal(top_up)


@pytest.mark.census("federcasa")
def test_federcasa_offsets_the_whole_benefit_until_recovery() -> None:
    """EUR 100 ordinary quota less INAIL 60, then 75, with no expiry cap."""
    rules = _clause("federcasa")
    pay = _pay(3000, 30)
    on = date(2026, 3, 2)
    assert _day(rules, pay, on, 1).deduction == 0
    assert _day(rules, pay, on, 2).carenza == 100
    assert _day(rules, pay, on, 5).integration == 40
    assert _day(rules, pay, on, 92).integration == 25


@pytest.mark.census("funivie-anef")
@pytest.mark.parametrize(("day", "top_up"), [(180, 25), (181, 0)])
def test_cableway_last_paid_day(day: int, top_up: int) -> None:
    """EUR 3000/30 target minus 75 INAIL until day 180 inclusive."""
    r = _day(_clause("funivie-anef"), _pay(3000, 30), date(2026, 1, 3), day)
    assert r.indemnity == 75
    assert r.integration == top_up


@pytest.mark.census("trasporto-ferroviario-agens")
@pytest.mark.parametrize(
    ("average", "top_up"), [(None, "33.33"), (Decimal(3240), "53.33")]
)
def test_rail_average_target(average: Decimal | None, top_up: str) -> None:
    """Current 100/day or historical 120/day, less 60 grossed up at 10%."""
    on = date(2026, 4, 6)
    pay = _pay(3000, 30)
    event = WorkInjuryEvent(
        on, on + timedelta(days=4), prior_average_net_monthly_pay=average
    )
    rule, notices = on_prior_net_pay(_clause("trasporto-ferroviario-agens"), pay, event)
    assert rule is not None
    r = _day(rule, pay, on, 5)
    assert r.indemnity == 60
    assert r.integration == Decimal(top_up)
    assert bool(notices) == (average is None)
