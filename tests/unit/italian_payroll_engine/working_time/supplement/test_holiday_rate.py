"""The rate of a shift on a Sunday and on a holiday of another weekday.

Funzioni locali 2022-2024 art. 25 c. 5: a day shift earns 10%, 30% on a Sunday
and 100% on a "turno festivo infrasettimanale".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.policies import resolve_supplement

_CHAIN = MonthlyPayChain(base=Decimal(1680), seniority=Decimal(0), allowances=())
_SUNDAY, _HOLIDAY = Decimal("0.77"), Decimal("1.11")
_MONDAY = date(2026, 3, 9)


def _rate(day: date, patron: str | None = None, **clauses: object) -> Decimal:
    """Return the rate of eight hours on ``day`` with the clauses in every band.

    Returns:
        The rate of the band that pays them.
    """
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None
    bands = tuple(
        band.model_copy(update=clauses)
        for band in work.time_supplements.supplement_bands
    )
    supplements = work.time_supplements.model_copy(update={"supplement_bands": bands})
    rules = work.model_copy(update={"time_supplements": supplements})
    terms = HourlyTerms(
        ccnl=ccnl.model_copy(update={"work_rules": rules}),
        chain=_CHAIN,
        roles=frozenset(),
        patron_saint_day=patron,
    )
    return resolve_supplement(HolidayWorkEvent(day, hours=Decimal(8)), terms).rate


@pytest.mark.parametrize(
    ("day", "patron", "expected"),
    [
        (date(2026, 4, 6), None, _HOLIDAY),
        (date(2026, 4, 25), None, _HOLIDAY),
        (date(2026, 3, 8), None, _SUNDAY),
        (date(2026, 11, 1), None, _SUNDAY),
        (_MONDAY, "03-09", _HOLIDAY),
        (date(2026, 3, 8), "03-08", _SUNDAY),
        (_MONDAY, "03-10", None),
        (_MONDAY, None, None),
        (date(2026, 3, 7), None, None),
    ],
    ids=[
        "easter-monday",
        "holiday-on-a-saturday",
        "sunday",
        "holiday-on-a-sunday",
        "patron-saint",
        "patron-saint-on-a-sunday",
        "day-before-the-patron-saint",
        "weekday",
        "saturday",
    ],
)
def test_the_day_sets_the_rate(
    day: date, patron: str | None, expected: Decimal | None
) -> None:
    """Sunday first, then the holiday; any other day keeps the band's rate."""
    ordinary = _rate(_MONDAY)
    assert ordinary not in {_SUNDAY, _HOLIDAY}
    rate = _rate(day, patron, sunday_rate=_SUNDAY, holiday_rate=_HOLIDAY)
    assert rate == (ordinary if expected is None else expected)


def test_a_band_without_the_clause_keeps_its_rate_on_every_day() -> None:
    """The other contracts pay Easter Monday and a Sunday as before."""
    ordinary = _rate(_MONDAY)
    assert _rate(date(2026, 4, 6)) == ordinary
    assert _rate(date(2026, 4, 6), sunday_rate=_SUNDAY) == ordinary
    assert _rate(date(2026, 3, 8), holiday_rate=_HOLIDAY) == ordinary


def test_a_day_without_premium_comes_before_the_holiday() -> None:
    """A date the clause names pays no premium even when it is a holiday."""
    assert (
        _rate(date(2026, 4, 6), no_premium_days=("04-06",), holiday_rate=_HOLIDAY) == 0
    )


@pytest.mark.parametrize(
    ("day", "patron", "festive"),
    [
        (date(2026, 3, 7), None, True),
        (date(2026, 4, 5), None, True),
        (date(2026, 4, 30), None, True),
        (date(2026, 12, 31), None, True),
        (_MONDAY, "03-10", True),
        (_MONDAY, "03-09", False),
        (date(2026, 3, 8), None, False),
        (date(2026, 5, 1), None, False),
        (date(2026, 3, 6), None, False),
    ],
    ids=[
        "saturday",
        "sunday-before-a-holiday",
        "before-a-holiday",
        "new-year-eve",
        "before-the-patron-saint",
        "patron-saint-itself",
        "sunday-itself",
        "holiday-itself",
        "friday",
    ],
)
def test_the_eve_has_the_rate_of_the_night_it_opens(
    day: date, patron: str | None, *, festive: bool
) -> None:
    """Art. 25 c. 3 e: from 22:00 of the day before a Sunday or a holiday."""
    eve = Decimal("0.99")
    expected = eve if festive else _rate(_MONDAY)
    assert _rate(day, patron, eve_rate=eve) == expected


def test_the_day_itself_comes_before_the_eve_of_the_next() -> None:
    """Easter Sunday opens a holiday, 25 April 2026 a Sunday: each keeps its own."""
    eve = Decimal("0.99")
    assert _rate(date(2026, 4, 5), sunday_rate=_SUNDAY, eve_rate=eve) == _SUNDAY
    assert _rate(date(2026, 4, 25), holiday_rate=_HOLIDAY, eve_rate=eve) == _HOLIDAY
