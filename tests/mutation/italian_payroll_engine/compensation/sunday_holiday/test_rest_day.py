"""A holiday falling on the worker's weekly rest day, Turismo art. 127 c. 4.

FIPE art. 131 c. 4, art. 133 c. 4 and art. 159 (CCNL Pubblici Esercizi
2018) carry the same words and divisor for both FIPE rulesets, as do
Industria Turistica arts. 86, 87 and 108 (2016) and Turismo Confesercenti
arts. 117, 118 and 142 (2003).  Pulizia artigianato art. 23 adds Easter
and 4 October and keeps 4 November on the first Sunday of November.  BCC
arts. 98 and 126 pay the holidays of the law on the rest day at the daily
pay of art. 114: 90.66% of a twelfth of thirteen monthly pays, over 21.5.

"A tutto il personale assente nelle giornate di festività, per riposo
settimanale [...] dovrà essere corrisposta una giornata di retribuzione
contrattuale" (art. 127 c. 4, CCNL Turismo 2010), 4 November included on
its own date (art. 128 c. 4); the daily pay is the monthly pay over 26
(art. 150).  L. 260/1949 art. 5 still pays the statutory holidays on the
Sunday of the calendar.  In 2026 Easter Monday is 6 April, 25 April a
Saturday, 4 October and 1 November Sundays, 4 November a Wednesday; 25
April 2027 is a Sunday.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.sunday_holiday.services import (
    CAPABILITY,
    CLAUSE_LIMITATION,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_TURISMO = ("turismo-federalberghi", "4")
_COMMERCIO = ("commercio-confcommercio", "4")
_FIPE = ("pubblici-esercizi-fipe-angem", "4")
_FIPE_COLLETTIVA = ("pubblici-esercizi-fipe-angem-ristorazione-collettiva", "4")
_FEDERTURISMO = ("industria-turistica-federturismo", "B1")
_CONFESERCENTI = ("turismo-confesercenti", "4")
_PULIZIA = ("pulizia-artigianato-confartigianato", "3")
_BCC = ("bcc-credito-cooperativo", "3AP1")
_SAME_CLAUSE = [_FIPE, _FIPE_COLLETTIVA, _FEDERTURISMO, _CONFESERCENTI]
_SAME_IDS = [c for c, _ in _SAME_CLAUSE]
_CENT = Decimal("0.01")


def _run(
    ccnl: tuple[str, str],
    year: int,
    month: int,
    rest: Weekday = Weekday.SUNDAY,
    dates: frozenset[date] | None = None,
) -> PeriodResult:
    slug, level = ccnl
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year, month),
            payment_date=date(year, month, 27),
            ccnl_id=slug,
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=EmploymentSector.PRIVATE,
            weekly_rest_day=rest,
            weekly_rest_days=dates,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _paid(result: PeriodResult) -> tuple[str, Decimal] | None:
    """Return the days and amount of the quota.

    Returns:
        The days and amount of the one decision, ``None`` without one.
    """
    decisions = [d for d in result.decisions if d.capability == CAPABILITY]
    if not decisions:
        return None
    (decision,) = decisions
    assert decision.amount is not None
    return str(decision.inputs["days"]), decision.amount


def _limited(result: PeriodResult) -> bool:
    return CLAUSE_LIMITATION in {lim.id for lim in result.limitations}


def _quota(result: PeriodResult) -> Decimal:
    """Return the daily pay of art. 150.

    Returns:
        The monthly pay of the run less the quota, over 26.
    """
    paid = _paid(result)
    assert paid is not None
    monthly = result.period_gross - paid[1]
    return (monthly / 26).quantize(_CENT, rounding=ROUND_HALF_UP)


@pytest.mark.parametrize(
    ("year", "month", "rest", "days"),
    [
        (2026, 11, Weekday.SUNDAY, "2026-11-01"),
        (2026, 11, Weekday.WEDNESDAY, "2026-11-04"),
        (2026, 4, Weekday.MONDAY, "2026-04-06"),
        (2026, 4, Weekday.SATURDAY, "2026-04-25"),
        (2027, 4, Weekday.MONDAY, "2027-04-25"),
    ],
    ids=[
        "ognissanti-on-sunday-rest",
        "fourth-november-on-wednesday-rest",
        "easter-monday-on-monday-rest",
        "liberation-on-saturday-rest",
        "liberation-on-sunday-by-law",
    ],
)
def test_a_holiday_on_the_rest_day_pays_one_day(
    year: int, month: int, rest: Weekday, days: str
) -> None:
    """One twenty-sixth of the monthly pay for each such holiday."""
    result = _run(_TURISMO, year, month, rest)

    assert _paid(result) == (days, _quota(result))
    assert not _limited(result)


def test_rotating_rest_selects_only_the_stated_holiday() -> None:
    """December 2026 has Friday 25 and Saturday 26: only Friday is rest.

    Monthly pay 1695.69 / 26 = 65.22 rounded to cents: one quota, not two.
    """
    friday = frozenset({date(2026, 12, 25), date(2026, 12, 18)})
    result = _run(_TURISMO, 2026, 12, dates=friday)
    assert _paid(result) == ("2026-12-25", Decimal("65.22"))
    saturday = _run(_TURISMO, 2026, 12, dates=frozenset({date(2026, 12, 26)}))
    assert _paid(saturday) == ("2026-12-26", Decimal("65.22"))
    other = _run(_TURISMO, 2026, 12, dates=frozenset({date(2026, 12, 18)}))
    assert _paid(other) is None
    assert _paid(_run(_TURISMO, 2026, 12, dates=frozenset())) is None
    assert _paid(_run(_TURISMO, 2026, 12, dates=None)) == _paid(
        _run(_TURISMO, 2026, 12)
    )


def test_rotating_rest_on_easter_and_fourth_november() -> None:
    """One of Easter 5 April and Monday 6 April, or 4 November, pays 1/26."""
    easter = _run(_PULIZIA, 2026, 4, dates=frozenset({date(2026, 4, 5)}))
    paid = _paid(easter)
    assert paid is not None
    assert paid[0] == "2026-04-05"
    fourth = _run(_TURISMO, 2026, 11, dates=frozenset({date(2026, 11, 4)}))
    assert _paid(fourth) == ("2026-11-04", _quota(fourth))


def test_ognissanti_and_the_first_sunday_are_one_day() -> None:
    """1 November 2026 is not also 4 November: the 4th is a Wednesday."""
    result = _run(_TURISMO, 2026, 11)

    assert _paid(result) == ("2026-11-01", _quota(result))


@pytest.mark.parametrize(
    ("year", "month", "rest"),
    [
        (2026, 11, Weekday.MONDAY),
        (2026, 4, Weekday.SUNDAY),
        (2027, 3, Weekday.SATURDAY),
    ],
    ids=["ognissanti-on-sunday", "holidays-on-workdays", "easter-monday-workday"],
)
def test_a_holiday_off_the_rest_day_pays_nothing(
    year: int, month: int, rest: Weekday
) -> None:
    """A clause holiday on a Sunday that is not the rest day is not paid."""
    result = _run(_TURISMO, year, month, rest)

    assert _paid(result) is None
    assert not _limited(result)


def test_a_holiday_the_clause_leaves_out_on_the_rest_day_takes_the_law() -> None:
    """4 October 2026, not in art. 127: the law pays no quota, nothing open."""
    result = _run(_TURISMO, 2026, 10)

    assert _paid(result) is None
    assert not _limited(result)


@pytest.mark.parametrize("ccnl", _SAME_CLAUSE, ids=_SAME_IDS)
@pytest.mark.parametrize(
    ("year", "month", "rest", "days"),
    [
        (2026, 11, Weekday.WEDNESDAY, "2026-11-04"),
        (2026, 12, Weekday.FRIDAY, "2026-12-25"),
        (2026, 4, Weekday.SATURDAY, "2026-04-25"),
    ],
    ids=["fourth-november", "christmas-on-friday-rest", "liberation-on-saturday"],
)
def test_the_same_clause_pays_a_holiday_on_the_rest_day(
    ccnl: tuple[str, str], year: int, month: int, rest: Weekday, days: str
) -> None:
    """The holiday and 4 November on the rest day pay one twenty-sixth."""
    result = _run(ccnl, year, month, rest)

    assert _paid(result) == (days, _quota(result))
    assert not _limited(result)


@pytest.mark.parametrize("ccnl", _SAME_CLAUSE, ids=_SAME_IDS)
def test_the_same_clause_pays_nothing_off_the_rest_day(ccnl: tuple[str, str]) -> None:
    """1 November 2026 is a Sunday, the rest day a Monday: nothing is due."""
    result = _run(ccnl, 2026, 11, Weekday.MONDAY)

    assert _paid(result) is None


@pytest.mark.parametrize(
    ("year", "month", "rest", "days"),
    [
        (2026, 11, Weekday.SUNDAY, "2026-11-01,2026-11-01"),
        (2026, 4, Weekday.SUNDAY, "2026-04-05"),
        (2026, 10, Weekday.SUNDAY, "2026-10-04"),
        (2026, 4, Weekday.MONDAY, "2026-04-06"),
    ],
    ids=["ognissanti-and-fourth-november", "easter", "fourth-october", "easter-monday"],
)
def test_pulizia_pays_its_holidays_on_the_rest_day(
    year: int, month: int, rest: Weekday, days: str
) -> None:
    """Art. 23 pays each holiday of letters b) and c) on the rest day."""
    result = _run(_PULIZIA, year, month, rest)

    paid = _paid(result)
    assert paid is not None
    assert paid[0] == days
    assert not _limited(result)


def test_pulizia_keeps_the_fourth_of_november_on_sunday() -> None:
    """A Wednesday rest does not move 4 November off the first Sunday."""
    result = _run(_PULIZIA, 2026, 11, Weekday.WEDNESDAY)

    assert _paid(result) is None
    assert not _limited(result)


@pytest.mark.census("bcc-credito-cooperativo")
@pytest.mark.parametrize(
    ("month", "rest", "days"),
    [
        (11, Weekday.SUNDAY, "2026-11-01"),
        (10, Weekday.SUNDAY, "2026-10-04"),
        (12, Weekday.FRIDAY, "2026-12-25"),
    ],
    ids=["ognissanti", "fourth-october", "christmas-on-friday-rest"],
)
def test_bcc_pays_the_art_114_daily_pay(month: int, rest: Weekday, days: str) -> None:
    """Thirteen monthly pays over twelve, at 90.66%, over 21.5 days."""
    result = _run(_BCC, 2026, month, rest)

    (decision,) = [d for d in result.decisions if d.capability == CAPABILITY]
    monthly = Decimal(str(decision.inputs["monthly"]))
    daily = monthly * 13 / 12 * Decimal("0.9066") / Decimal("21.5")
    assert _paid(result) == (days, daily.quantize(_CENT, rounding=ROUND_HALF_UP))
    assert str(decision.inputs["yearly_payments"]) == "13"
    assert str(decision.inputs["annual_share"]) == "0.9066"
    assert not _limited(result)


def test_bcc_does_not_pay_the_fourth_of_november() -> None:
    """4 November is no holiday of the law: a Wednesday rest gets nothing."""
    result = _run(_BCC, 2026, 11, Weekday.WEDNESDAY)

    assert _paid(result) is None


@pytest.mark.census("commercio-confcommercio")
def test_a_sunday_clause_ignores_the_rest_day() -> None:
    """Commercio art. 154 pays 1 November 2026 on the Sunday, rest or not."""
    sunday = _run(_COMMERCIO, 2026, 11)
    monday = _run(_COMMERCIO, 2026, 11, Weekday.MONDAY)

    assert _paid(monday) == _paid(sunday)
    paid = _paid(sunday)
    assert paid is not None
    assert paid[0] == "2026-11-01,2026-11-01"
