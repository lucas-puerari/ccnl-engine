"""Logistica arts. 24 and 61 c. 3: ferie and pay divisors (pp. 45, 86).

Read on the page images:

- art. 24 c. 1: "22 giorni lavorativi indipendentemente dall'anzianità di
  servizio.  Al fine delle ferie il sabato non viene considerato giornata
  lavorativa"; c. 1 bis: "Il personale non viaggiante il cui orario [...] è
  distribuito su 6 giorni avrà diritto ad un periodo di riposo retribuito di
  26 giorni lavorativi";
- art. 61 c. 3: "La retribuzione giornaliera del personale si ottiene
  dividendo la retribuzione mensile per 22.  Per il personale non
  viaggiante, in caso di orario di lavoro settimanale distribuito su 6
  giorni [...] per 26.  La retribuzione oraria si ottiene dividendo la
  retribuzione mensile per 168."

The six-day rules are for the non-travelling staff only: the travelling
bundle keeps 22 and the divisor of 22 on any week.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])


@_BOTH
def test_twenty_two_days_of_ferie_and_a_divisor_of_22(ccnl: str) -> None:
    """Art. 24 c. 1 and art. 61 c. 3 on a five-day week."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.absence_rules is not None
    assert work.leave_rules.default_annual_days == Decimal(22)
    assert work.absence_rules.daily_divisor_method is DailyDivisorMethod.BY_22


@_BOTH
def test_the_hourly_divisor_is_168(ccnl: str) -> None:
    """Art. 61 c. 3, the hourly pay."""
    hourly = load_ccnl(ccnl).parameters.hourly_divisor
    assert hourly.value_at(date(2026, 6, 1)) == Decimal(168)


@_BOTH
def test_the_six_day_week_of_the_non_travelling_staff(ccnl: str) -> None:
    """Art. 24 c. 1 bis and art. 61 c. 3: 26 days, divisor 26; none on board."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.absence_rules is not None
    leave = [(e.days, e.annual_days) for e in work.leave_rules.week_days_annual_days]
    divisors = [(m.days, m.method) for m in work.absence_rules.week_days_methods]

    expected = ccnl == _STAFF
    assert leave == ([(6, Decimal(26))] if expected else [])
    assert divisors == ([(6, DailyDivisorMethod.BY_26)] if expected else [])
