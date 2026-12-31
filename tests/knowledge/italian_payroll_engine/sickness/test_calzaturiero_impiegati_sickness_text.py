"""Calzaturiero art. 108: the impiegato's sickness, six months full, then half.

CCNL 2013, PDF p. 158: "l'intera retribuzione normale di fatto per i primi 6
mesi di assenza ed alla metà di essa, per il periodo eccedente il 6° mese
sino al termine della conservazione del posto di lavoro".  The bundle's
general rules: 100% to day 180, 50% from day 181 (months of 30 days).

EUR 2600 a month, 100 a day (1/26), Sundays out, no INPS indemnity.  An
illness of 200 days from Monday 6 July 2026:

- July: 23 days at 100, the 3 waiting days (300) and 20 more (2000);
- December, a whole month: 26 quotas of 100;
- January 2027: 1 January is day 180 at 100; 2 to 21 January (17 days
  without Sundays) are past the sixth month at 50: 100 + 850 = 950.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

_FIRST = date(2026, 7, 6)


def _terms(*, intermedio: bool = False) -> SicknessTerms:
    work = load_ccnl("calzaturiero-assocalzaturifici").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    inps = InpsSickPayRates(
        carenza_days=3,
        bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
        annual_max_days=180,
        coverage=(SickPayCoverage(covered=False, source="synthetic test"),),
    )
    rules = (
        work.sickness_rules_by_role["intermedio"] if intermedio else work.sickness_rules
    )
    return SicknessTerms(
        rules=SickPayRules(inps, False, rules),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        category=WorkerCategory.IMPIEGATO,
    )


@pytest.mark.census("calzaturiero-assocalzaturifici")
@pytest.mark.parametrize(
    ("window", "paid"),
    [
        ((_FIRST, date(2026, 7, 31)), ("300.00", "2000.00")),
        ((date(2026, 12, 1), date(2026, 12, 31)), ("0", "2600.00")),
        ((date(2027, 1, 1), date(2027, 1, 21)), ("0", "950.00")),
    ],
    ids=["july", "december", "past-month-six"],
)
def test_six_months_full_then_half(
    window: tuple[date, date], paid: tuple[str, str]
) -> None:
    """The employer pays the whole of each month, half past the sixth."""
    episode = SicknessEpisode("a", _FIRST, _FIRST + timedelta(days=199))
    pay = episode_pay(episode, window, _terms())

    assert pay is not None
    assert pay.inps == 0
    assert (pay.carenza, pay.integration) == tuple(Decimal(v) for v in paid)


@pytest.mark.census("calzaturiero-assocalzaturifici")
def test_intermedio_starts_half_pay_after_six_calendar_months() -> None:
    """Art. 97, PDF p. 133: January 6 starts the seventh calendar month."""
    episode = SicknessEpisode("a", _FIRST, _FIRST + timedelta(days=199))
    pay = episode_pay(
        episode, (date(2027, 1, 1), date(2027, 1, 21)), _terms(intermedio=True)
    )

    assert pay is not None
    assert pay.inps == 0
    assert pay.integration == Decimal(1100)
