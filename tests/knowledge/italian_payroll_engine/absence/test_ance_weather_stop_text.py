"""The hours the weather stops a building site (Edilizia ANCE Artt. 8 and 9).

Coordinated text of 2025, p. 13.  Art. 8: "Qualora la sosta o le soste nel loro
complesso superino le due ore nella giornata, per il periodo di permanenza in
cantiere, comprese le prime due ore, l'impresa è tenuta a corrispondere
all'operaio la differenza tra il trattamento di integrazione salariale e la
retribuzione che avrebbe percepito se avesse lavorato."  Art. 9: the firm
advances the integration "sino ad un massimo, per il singolo operaio, di 150
ore di integrazione richieste e non ancora autorizzate dall'Inps".

The integration of an hour is the lower of 80% of its pay (D.Lgs. 148/2015
art. 3 c. 1) and the maximum of 2026 for the weather in building, 1,708.44
(INPS circ. 4/2026), over the hours of the month, less 5.84%.  March 2026 has
22 weekdays: 1,708.44 / 176 = 9.7070.  An hour of level 3 is (1,452.56 +
519.16 + 10.33) / 173 and the 23.45% of the first two over 173: 14.1296, 80%
of which is 11.3037.  Amounts worked out by hand.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-ance")
_THIRD = "edilizia-ance 3 operaio"
_ZERO = Decimal(0)
_SATURDAY = 5


def _stop(
    *days: tuple[int, str, str | None],
    pending: int = 0,
    month: int = 3,
    year: int = 2026,
) -> tuple[WeatherStopEvent]:
    """Return the stops of ``month``: day, hours, hours on the site.

    Returns:
        The one event of the run.
    """
    stated = tuple(
        WeatherStopDay(
            date(year, month, day),
            Decimal(hours),
            None if site is None else Decimal(site),
        )
        for day, hours, site in days
    )
    return (WeatherStopEvent(stated, Decimal(pending)),)


def _lines(result: PeriodResult) -> tuple[Decimal, Decimal]:
    """Return the advance of the integration and the pay of the firm.

    Returns:
        The amounts of the two lines, zero for one that is not there.
    """
    found = {item.kind: item.amount for item in result.pay_items}
    return (
        found.get("maternity_item", _ZERO),
        found.get("absence_integration_item", _ZERO),
    )


@pytest.mark.parametrize(
    ("day", "worked", "advance", "firm"),
    [
        pytest.param((3, "4", "4"), 172, "36.56", "17.69", id="four-hours-on-site"),
        pytest.param((3, "8", "0"), 168, "73.12", "0", id="sent-home"),
        pytest.param((3, "8", "3"), 168, "73.12", "13.27", id="three-hours-on-site"),
        pytest.param((3, "2.25", "2.25"), 173, "20.57", "9.95", id="past-two-hours"),
        pytest.param((3, "2", "2"), 174, "18.28", "0", id="two-hours"),
        pytest.param((3, "2", None), 174, "18.28", "0", id="two-hours-unstated"),
    ],
)
def test_the_integration_is_advanced_and_the_firm_pays_the_rest(
    day: tuple[int, str, str | None], worked: int, advance: str, firm: str
) -> None:
    """9.7070 x 0.9416 an hour of stop; 4.4225 an hour on the site past two."""
    result = building_payslip(_THIRD, hours=worked, events=_stop(day))
    assert _lines(result) == (Decimal(advance), Decimal(firm))
    assert not [i for i in result.issues if i.capability == "weather_stop"]


def test_the_firm_pays_the_hour_of_the_province() -> None:
    """At Vicenza the hour is 15.98: 6.28 an hour from the firm, 25.10 for four."""
    result = building_payslip(
        _THIRD, hours=172, province="IT-VI", events=_stop((3, "4", "4"))
    )
    assert _lines(result) == (Decimal("36.56"), Decimal("25.10"))


def test_the_pay_he_would_have_had_holds_the_rail_premium() -> None:
    """Art. 21 B, 15% of 11.3972 more: 15.8392 - 9.7070, for four hours."""
    result = building_payslip(
        f"{_THIRD} armamento_ferroviario", hours=172, events=_stop((3, "4", "4"))
    )
    assert _lines(result) == (Decimal("36.56"), Decimal("24.53"))


def test_the_first_level_is_under_the_maximum() -> None:
    """80% of 11.6928 is 9.3542, less than 9.7070: 70.46 and 18.71."""
    result = building_payslip(
        "edilizia-ance 1 operaio", hours=168, events=_stop((3, "8", "8"))
    )
    assert _lines(result) == (Decimal("70.46"), Decimal("18.71"))


def test_the_month_of_a_custode_is_longer() -> None:
    """Art. 6, 48 hours a week: the maximum is over 211.2 hours, 8.0892 each."""
    result = building_payslip(
        "edilizia-ance D1 operaio", hours=200, events=_stop((3, "9.6", "9.6"))
    )
    assert _lines(result) == (Decimal("73.12"), Decimal("20.90"))


def test_a_part_timer_has_the_hour_of_a_full_timer() -> None:
    """INPS msg. 17610/2012: the hours of the month are the full-time ones."""
    result = building_payslip(_THIRD, hours=84, weekly=20, events=_stop((3, "4", "4")))
    assert _lines(result) == (Decimal("36.56"), Decimal("17.69"))


@pytest.mark.parametrize(
    ("hired", "ended", "worked"),
    [
        (date(2026, 3, 10), None, 120),
        (date(2025, 5, 1), date(2026, 3, 12), 64),
    ],
    ids=["hired-in-its-week", "gone-in-its-week"],
)
def test_part_of_a_month_counts_the_saturdays(
    hired: date, ended: date | None, worked: int
) -> None:
    """Msg. 17610/2012: 40 / 6 x 26 days but Sundays, 9.8564 an hour.

    The stop is on Wednesday 11 March, between a hire of the Tuesday before
    and an end of the Thursday after.
    """
    result = building_payslip(
        _THIRD, hours=worked, hired=hired, ended=ended, events=_stop((11, "8", "8"))
    )
    assert _lines(result) == (Decimal("74.25"), Decimal("34.19"))


def test_a_stop_of_the_whole_month_is_advanced_for_150_hours() -> None:
    """22 days of eight hours are the 176 of March: 9.7070 x 150 x 0.9416."""
    stops = [
        (n, "8", "0") for n in range(1, 32) if date(2026, 3, n).weekday() < _SATURDAY
    ]
    result = building_payslip(_THIRD, hours=0, events=_stop(*stops))
    assert _lines(result) == (Decimal("1371.02"), _ZERO)


@pytest.mark.parametrize(
    ("pending", "advance"),
    [(126, "219.36"), (127, "210.22"), (140, "91.40"), (150, "0"), (170, "0")],
)
def test_the_advance_stops_at_150_hours(pending: int, advance: str) -> None:
    """24 hours of stop: all, 23, ten or none are left of the 150.

    The firm pays its own part whatever is left.
    """
    days = _stop((3, "8", "8"), (4, "8", "0"), (5, "8", "0"), pending=pending)
    result = building_payslip(_THIRD, hours=152, events=days)
    assert _lines(result) == (Decimal(advance), Decimal("35.38"))


def test_the_contributions_are_on_the_pay_of_the_firm_alone() -> None:
    """The advance is out of the INPS base; the TFR counts the whole hour.

    168 hours are 2,374.39 of pay and 176 are 2,487.46.  The TFR takes 176 hours
    in both months (art. 2120 c. 3 c.c.), less 0.50% of the contributions base:
    0.57 less of it when 113.07 of pay are missing.
    """
    whole = building_payslip(_THIRD, hours=176)
    stopped = building_payslip(_THIRD, hours=168, events=_stop((3, "8", "0")))
    short = building_payslip(_THIRD, hours=168)
    assert (
        stopped.contribution_breakdown.employee == short.contribution_breakdown.employee
    )
    assert tfr_quota(whole) == Decimal("171.03")
    assert tfr_quota(stopped) == Decimal("171.60")
    assert stopped.period_net > short.period_net


def test_hours_on_the_site_not_stated_leave_the_pay_of_the_firm_open() -> None:
    """The integration is advanced; the rest waits for the hours on the site."""
    result = building_payslip(_THIRD, hours=168, events=_stop((3, "8", None)))
    assert _lines(result) == (Decimal("73.12"), _ZERO)
    (issue,) = [i for i in result.issues if i.capability == "weather_stop"]
    assert (issue.code, issue.fact) == ("weather_stop_on_site_unknown", "on_site")


@pytest.mark.parametrize(
    ("events", "reason"),
    [
        (_stop((3, "0.5", "0.5")), "is not counted"),
        (_stop(*((n, "24", "0") for n in range(2, 10))), "the month holds 176"),
        (_stop((3, "4", "4")) + _stop((4, "4", "4")), "state its days in one event"),
        (_stop((3, "4", "4"), month=4), "is outside period"),
    ],
    ids=["half-an-hour", "too-many-hours", "two-events", "another-month"],
)
def test_stops_the_clause_does_not_hold_are_refused(
    events: tuple[WeatherStopEvent, ...], reason: str
) -> None:
    """Art. 8: a stop up to 30 minutes is worked time, whatever its cause."""
    with pytest.raises(InvalidInputError, match=reason):
        building_payslip(_THIRD, hours=170, events=events)


def test_the_maximum_of_2027_is_not_published() -> None:
    """INPS gives it in January 2027: until then nothing is posted."""
    result = building_payslip(
        _THIRD, year=2027, hours=168, events=_stop((3, "8", "8"), year=2027)
    )
    assert _lines(result) == (_ZERO, _ZERO)
    codes = [i.code for i in result.issues if i.capability == "weather_stop"]
    assert codes == ["weather_stop_maximum_unknown"]


def test_a_worker_paid_by_the_month_has_no_clause() -> None:
    """The clause of the building CCNLs is of the operai: the run says so."""
    result = building_payslip(
        "edilizia-pmi-confapi-aniem 3 impiegato", events=_stop((3, "8", "8"))
    )
    assert _lines(result) == (_ZERO, _ZERO)
    codes = [i.code for i in result.issues if i.capability == "weather_stop"]
    assert codes == ["weather_stop_not_modelled"]
