"""An unpaid absence of some hours: the price of the hour, up to the day.

Each CCNL prints an hourly divisor and a daily one; no clause stops the hours of
a date at the day, our reading.  New hires in April 2026, one hour, three hours
and a whole day stated in hours on Wednesday 8 April:

- Autoscuole art. 13 c. 3 (p. 16): 1/170 and 1/22.  1,437.20 at level 3.
- Turismo arts. 150-151 (pp. 134-135): 1/172 and 1/26.  1,660.69 at level 4.
- FIPE and ristorazione arts. 159-160 (p. 116): the same.  1,652.69 at level 4.
- Federturismo arts. 108-109 (pp. 117-118): the same.  1,771.21 at level C1.
- Lavoro domestico, chiarimento a verbale 1 (p. 56): the weekly hours x 52 / 12
  and 1/26.  54 hours are 234, 1,682.42 at level DS (1,474.73 and 207.69); 40
  are 173.33, 1,728.13 at DS; 30 are 130, 737.39 at BS (art. 14 c. 2).
- Commercio arts. 214-215 and 240 (pp. 226-227, 240), DMO arts. 193-194 and 220,
  Confesercenti arts. 214-215 and 240: 1/168 and 1/26.  1,783.75 at level IV.
- Studi arts. 137 and 155 (pp. 122, 133): 1/170 and 1/26.  1,706.37 at level 3.
- Logistica art. 61 c. 3 (p. 86): 1/168 and 1/22.  2,000.37 at level 3S and
  2,021.61 at C3.
- Cooperative sociali arts. 41 and 75 (pp. 74, 106): 1/165 for each hour lost,
  whatever the day costs.  1,545.21 at level C1, 1/26 a day (art. 59, p. 96).
- Confapi art. 38 (p. 112) and Federmeccanica Sez. IV Tit. IV art. 3 (p. 132 of
  the definitive text of 29 July 2026): 1/173, "ai fini dei vari istituti
  contrattuali".  No clause sets a day: it is refused.  2,206.20 at level 5 and
  2,158.26 at C3.
- Pulizia artigianato arts. 34 and 56 (pp. 19, 31): 1/173 and 1/26, or 1/22 on
  five days.  1,304.97 and 88.17 at level 5, 1,393.14.
- Hotels with one and two stars: as Turismo.  1,653.86 at level 4.
- Multiservizi arts. 19 and 23 (pp. 40, 42) and the short permits (p. 54): 1/173
  and 1/22.  1,343.50 at level 2 for the cooperatives and 1,303.50 for ANIP.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_LIVE_IN = "lavoro-domestico-convivente"
_FIPE = "pubblici-esercizi-fipe-angem"
_CONFAPI = "metalmeccanico-confapi"
_FEDERMECCANICA = "metalmeccanico-federmeccanica"


def _off(hours: int, day: int = 8, days: int | None = None) -> AbsenceEvent:
    return AbsenceEvent(date(2026, 4, day), Decimal(hours), working_days=days)


def _run(ccnl_id: str, level: str, *events: AbsenceEvent) -> PeriodResult:
    """Return April 2026 of a full-time worker with ``events``.

    Returns:
        The result of the run.
    """
    if "domestico" in ccnl_id:
        return domestic_month(ccnl_id, level, 4, *events)
    return regular_period(ccnl_id=ccnl_id, level_code=level, month=4, events=events)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "one", "three", "day"),
    [
        ("autoscuole-unasca", "3", "8.45", "25.36", "65.33"),
        ("turismo-federalberghi", "4", "9.66", "28.97", "63.87"),
        (_FIPE, "4", "9.61", "28.83", "63.57"),
        (f"{_FIPE}-ristorazione-collettiva", "4", "9.61", "28.83", "63.57"),
        ("industria-turistica-federturismo", "C1", "10.30", "30.89", "68.12"),
        (_LIVE_IN, "DS", "7.19", "21.57", "64.71"),
        ("lavoro-domestico-non-convivente", "DS", "9.97", "29.91", "66.47"),
        (f"{_LIVE_IN}-orario-ridotto", "BS", "5.67", "17.02", "28.36"),
        ("commercio-confcommercio", "4", "10.62", "31.85", "68.61"),
        ("dmo-federdistribuzione", "IV", "10.62", "31.85", "68.61"),
        ("terziario-confesercenti", "IV", "10.62", "31.85", "68.61"),
        ("studi-professionali-confprofessioni", "3", "10.04", "30.11", "65.63"),
        ("logistica-trasporto-confetra", "3S", "11.91", "35.72", "90.93"),
        ("logistica-trasporto-confetra-viaggiante", "C3", "12.03", "36.10", "91.89"),
        ("pulizia-artigianato-confartigianato", "5", "8.05", "24.16", "53.58"),
        ("turismo-federalberghi-alberghi-minori", "4", "9.62", "28.85", "63.61"),
        ("multiservizi-cooperative-confapi", "2", "7.77", "23.30", "61.07"),
        ("multiservizi-anip", "2", "7.53", "22.60", "59.25"),
    ],
)
def test_the_hours_of_a_date_take_the_hour_up_to_the_day(
    ccnl_id: str, level: str, one: str, three: str, day: str
) -> None:
    """Turismo: 1,660.69 / 172 = 9.66, x 3 = 28.97; / 26 = 63.87 for the day.

    Ten hours of one date, and one working day, deduct the day; the eight at
    172 would be 77.24.
    """
    amounts = [
        _run(ccnl_id, level, event).unpaid_absence_deduction
        for event in (_off(1), _off(3), _off(10), _off(8, days=1))
    ]

    assert amounts == [Decimal(x) for x in (one, three, day, day)]


def test_the_cooperative_sociali_price_each_hour_lost() -> None:
    """1,545.21 / 165: 9.36, 74.92 for eight hours; the day is 59.43."""
    amounts = [
        _run("cooperative-sociali", "C1", event).unpaid_absence_deduction
        for event in (_off(1), _off(8), _off(8, days=1))
    ]

    assert amounts == [Decimal("9.36"), Decimal("74.92"), Decimal("59.43")]


@pytest.mark.parametrize(
    ("ccnl_id", "level", "one", "eight"),
    [
        (_CONFAPI, "5", "12.75", "102.02"),
        (_FEDERMECCANICA, "C3", "12.48", "99.80"),
    ],
)
def test_the_metalmeccanici_have_the_hour_and_no_day(
    ccnl_id: str, level: str, one: str, eight: str
) -> None:
    """2,206.20 / 173 = 12.75 and 2,158.26 / 173 = 12.48; x 8 = 102.02 and 99.80.

    The hour is the CCNL's own, so no notice; the day needs the caller's rate.
    """
    result = _run(ccnl_id, level, _off(1))

    assert result.unpaid_absence_deduction == Decimal(one)
    assert not [i for i in result.issues if i.capability == "absence" and not i.fact]
    assert _run(ccnl_id, level, _off(8)).unpaid_absence_deduction == Decimal(eight)
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        _run(ccnl_id, level, _off(8, days=1))


def test_two_absences_on_one_date_cost_its_day() -> None:
    """FIPE: six hours and two of the 8th share 1,652.69 / 26 = 63.565.

    47.67 and 15.89, each to the cent: 63.56, a cent under the day.
    On two dates they are 57.65 and 19.22, 76.87 by the hour.
    """
    same = _run(_FIPE, "4", _off(6), _off(2))
    apart = _run(_FIPE, "4", _off(6), _off(2, day=9))

    assert same.unpaid_absence_deduction == Decimal("63.56")
    assert apart.unpaid_absence_deduction == Decimal("76.87")


def test_hours_on_a_day_already_off_deduct_nothing_more() -> None:
    """The 8th is off whole, 63.57: the late hours stated on it are in the day."""
    result = _run(_FIPE, "4", _off(8, days=1), _off(2))

    assert result.unpaid_absence_deduction == Decimal("63.57")


def test_the_hours_of_a_part_timer_stop_at_his_day() -> None:
    """FIPE, 20 hours of 40: 826.35 a month, 31.78 a day of four hours.

    An hour is 9.61, as for a full-timer; the four would be 38.43.  No pattern
    is stated, so the run says that it took the day as horizontal.
    """
    hired = date(2026, 1, 1)
    worker = Employment(
        ccnl_id=_FIPE,
        level_code="4",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired, None),
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        roles=frozenset(),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    one, four = (
        regular_period(
            ccnl_id=_FIPE, level_code="4", month=4, employment=worker, events=(event,)
        )
        for event in (_off(1), _off(4))
    )

    notice = "part_time_day_taken_as_horizontal"
    assert one.unpaid_absence_deduction == Decimal("9.61")
    assert four.unpaid_absence_deduction == Decimal("31.78")
    assert notice not in {i.code for i in one.issues}
    assert notice in {i.code for i in four.issues}
