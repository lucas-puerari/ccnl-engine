"""4 November worked: the hours are paid, without the maggiorazione.

Turismo art. 128 c. 2 for the day L. 54/1977 took out of the holidays.  The
holiday band of Commercio with that day named: 8 hours on Wednesday 4
November 2026 pay no premium, on 8 December they do.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import SupplementWork
from italian_payroll_engine.working_time.supplement.policies import (
    SupplementPay,
    resolve_supplement,
)

_CHAIN = MonthlyPayChain(base=Decimal(1680), seniority=Decimal(0), allowances=())


def _terms(days: tuple[str, ...], sunday: Decimal | None = None) -> HourlyTerms:
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None
    bands = tuple(
        band.model_copy(update={"no_premium_days": days, "sunday_rate": sunday})
        for band in work.time_supplements.supplement_bands
    )
    supplements = work.time_supplements.model_copy(update={"supplement_bands": bands})
    rules = work.model_copy(update={"time_supplements": supplements})
    return HourlyTerms(
        ccnl=ccnl.model_copy(update={"work_rules": rules}),
        chain=_CHAIN,
        roles=frozenset(),
    )


def _pay(day: date, days: tuple[str, ...] = ("11-04",)) -> SupplementPay:
    return resolve_supplement(HolidayWorkEvent(day, hours=Decimal(8)), _terms(days))


def test_the_named_day_pays_the_hours_alone() -> None:
    """No premium on 4 November; the hours paid apart stay due."""
    fourth, eighth = _pay(date(2026, 11, 4)), _pay(date(2026, 12, 8))
    assert (fourth.amount, fourth.rate) == (Decimal(0), Decimal(0))
    assert fourth.band.work is SupplementWork.HOLIDAY
    assert fourth.apart == eighth.apart > 0
    assert eighth.rate > 0
    assert eighth.amount > 0


def test_every_day_has_the_premium_without_the_clause() -> None:
    """A CCNL that names no day pays 4 November as the other holidays."""
    assert _pay(date(2026, 11, 4), ()).rate == _pay(date(2026, 12, 8)).rate


def test_a_sunday_has_its_own_rate() -> None:
    """Chimica art. 3 D 17: 1 November 2026, not Saturday 31 October nor Monday 2."""
    terms = _terms((), Decimal(1))
    rates = {
        day: resolve_supplement(HolidayWorkEvent(day, hours=Decimal(8)), terms).rate
        for day in (date(2026, 10, 31), date(2026, 11, 1), date(2026, 11, 2))
    }
    other = _pay(date(2026, 12, 8)).rate
    assert list(rates.values()) == [other, Decimal(1), other]
    named = _terms(("11-01",), Decimal(1))
    event = HolidayWorkEvent(date(2026, 11, 1), hours=Decimal(8))
    assert resolve_supplement(event, named).rate == 0
