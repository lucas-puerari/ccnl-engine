"""Building cooperatives and building PMI: overtime, night, holidays, part time.

Cooperatives: CCNL of 24 May 2004 (CNEL 657), renewal of 24 June 2008 (CNEL 985).
PMI: text of Confapi Aniem of 15 April 2025, PDF pages.  March 2026.

- Operaio of level 3 (coop art. 59 of 2008, PMI art. 19, p. 45): an hour of 1,964.85
  / 173 and of 1,934.38 / 173.  Ten hours at 135, 140, 155 and 170%; eight ordinary
  hours at night 28%, only by night 16%, guard 8%, shifts 9% and 12%; holiday 145
  and 150%; Sunday with another rest 8%; rest day moved without notice 45%.
- Impiegato of level 5 (coop art. 90, PMI art. 54, pp. 89-90): 2,260.87 and 2,156.29
  over 173.  135, 147, 155 and 170%; night 34%, in shifts 11% (coop) and 10% (PMI);
  holiday 145 and 150%.
- Saturday of a six-day week 8% (coop arts. 46 and 79, PMI arts. 5 and 44).
- Part time (coop art. 30 bis of 2008, PMI art. 96 bis): supplementary and added hours
  20%, moved 10%; the ten hours of an operaio count twelve for his percentages.
- A quadro of the coops has the 170.00 in his hour (art. 90 names n. 7 of art. 80):
  (2,917.38 + 170) / 173; the PMI list has no function allowance.
- PMI art. 44 counts the 25% of a manager in the Saturday (n. 7 of art. 45): 2,695.36 /
  173; art. 54 not in the overtime.  The 5% of a graduate is in both: 2,237.89 / 173.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import SecondLevelAgreement, SecondLevelElement
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_COOP, _PMI = "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
_DAY = date(2026, 3, 10)
_EIGHT, _TEN = Decimal(8), Decimal(10)
_OPERAIO, _CLERK = "3 operaio", "5 impiegato"


def _paid(who: str, event: WorkEvent, weekly: int | None = None) -> Decimal:
    """Return what ``event`` adds to the gross of March 2026.

    Returns:
        The gross with it less the gross without.
    """
    hours = 80 if "operaio" in who else None
    plain = building_payslip(who, hours=hours, weekly=weekly)
    paid = building_payslip(who, hours=hours, weekly=weekly, events=(event,))
    return paid.period_gross - plain.period_gross


@pytest.mark.parametrize(
    ("worker", "kind", "coop", "pmi"),
    [
        (_OPERAIO, OvertimeKind.WEEKDAY, "153.33", "150.95"),
        (_OPERAIO, OvertimeKind.NIGHT, "159.01", "156.54"),
        (_OPERAIO, OvertimeKind.HOLIDAY, "176.04", "173.31"),
        (_OPERAIO, OvertimeKind.NIGHT_HOLIDAY, "193.08", "190.08"),
        (_CLERK, OvertimeKind.WEEKDAY, "176.43", "168.27"),
        (_CLERK, OvertimeKind.NIGHT, "192.11", "183.22"),
        (_CLERK, OvertimeKind.HOLIDAY, "202.56", "193.19"),
        (_CLERK, OvertimeKind.NIGHT_HOLIDAY, "222.17", "211.89"),
    ],
)
def test_the_overtime(worker: str, kind: OvertimeKind, coop: str, pmi: str) -> None:
    """Ten hours and their premium, without the EDR."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=kind)
    assert _paid(f"{_COOP} {worker}", event) == Decimal(coop)
    assert _paid(f"{_PMI} {worker}", event) == Decimal(pmi)


@pytest.mark.parametrize(
    ("worker", "coop", "pmi"),
    [
        (_OPERAIO, "25.44", "25.05"),
        ("3 operaio notturno_continuativo", "14.54", "14.31"),
        ("3 operaio guardiano", "7.27", "7.16"),
        (_CLERK, "35.55", "33.90"),
    ],
    ids=["28%", "16%_night_only_jobs", "8%_guard", "34%_impiegato"],
)
def test_the_night(worker: str, coop: str, pmi: str) -> None:
    """Eight ordinary hours at night."""
    event = NightShiftEvent(event_date=_DAY, hours=_EIGHT)
    assert _paid(f"{_COOP} {worker}", event) == Decimal(coop)
    assert _paid(f"{_PMI} {worker}", event) == Decimal(pmi)


@pytest.mark.parametrize(
    ("worker", "kind", "coop", "pmi"),
    [
        (_OPERAIO, ShiftKind.DAY, "8.18", "8.05"),
        (_OPERAIO, ShiftKind.NIGHT, "10.90", "10.73"),
        (_CLERK, ShiftKind.NIGHT, "11.50", "9.97"),
    ],
)
def test_the_shifts(worker: str, kind: ShiftKind, coop: str, pmi: str) -> None:
    """9% by day, 12% at night; impiegati 11% (coop) and 10% (PMI) at night."""
    event = ShiftWorkEvent(event_date=_DAY, hours=_EIGHT, kind=kind)
    assert _paid(f"{_COOP} {worker}", event) == Decimal(coop)
    assert _paid(f"{_PMI} {worker}", event) == Decimal(pmi)


@pytest.mark.parametrize(
    ("worker", "kind", "coop", "pmi"),
    [
        (_OPERAIO, HolidayWorkKind.HOLIDAY, "131.75", "129.70"),
        (_OPERAIO, HolidayWorkKind.NIGHT_HOLIDAY, "136.29", "134.18"),
        (_CLERK, HolidayWorkKind.HOLIDAY, "151.60", "144.58"),
        (_CLERK, HolidayWorkKind.NIGHT_HOLIDAY, "156.82", "149.57"),
    ],
)
def test_the_work_on_a_holiday(
    worker: str, kind: HolidayWorkKind, coop: str, pmi: str
) -> None:
    """The hours and 45%, or 50% at night out of the shifts."""
    event = HolidayWorkEvent(_DAY, hours=_EIGHT, kind=kind, in_periodic_shift=False)
    assert _paid(f"{_COOP} {worker}", event) == Decimal(coop)
    assert _paid(f"{_PMI} {worker}", event) == Decimal(pmi)


@pytest.mark.parametrize(
    ("day", "worker", "kind", "coop", "pmi"),
    [
        (15, _OPERAIO, HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "7.27", "7.16"),
        (18, _OPERAIO, HolidayWorkKind.REST_DAY, "40.89", "40.25"),
        (14, _OPERAIO, HolidayWorkKind.SATURDAY_SIXTH_DAY, "7.27", "7.16"),
        (14, _CLERK, HolidayWorkKind.SATURDAY_SIXTH_DAY, "8.36", "7.98"),
    ],
    ids=["sunday", "rest_moved", "saturday_operaio", "saturday_impiegato"],
)
def test_the_days_of_the_week(
    day: int, worker: str, kind: HolidayWorkKind, coop: str, pmi: str
) -> None:
    """The premium alone: the hours are in the month."""
    event = HolidayWorkEvent(
        date(2026, 3, day), hours=_EIGHT, kind=kind, in_periodic_shift=False
    )
    assert _paid(f"{_COOP} {worker}", event) == Decimal(coop)
    assert _paid(f"{_PMI} {worker}", event) == Decimal(pmi)


@pytest.mark.parametrize(
    ("worker", "kind", "coop", "pmi"),
    [
        # 136.29 + 6.75 + 25.21 and 134.18 + 6.64 + 24.83, on the 92 hours of the month
        (_OPERAIO, OvertimeKind.SUPPLEMENTARY, "168.25", "165.65"),
        (_OPERAIO, OvertimeKind.ELASTIC_INCREASE, "136.29", "134.18"),
        (_OPERAIO, OvertimeKind.ELASTIC_PLACEMENT, "11.36", "11.18"),
        (_CLERK, OvertimeKind.SUPPLEMENTARY, "156.82", "149.57"),
        (_CLERK, OvertimeKind.ELASTIC_INCREASE, "156.82", "149.57"),
        (_CLERK, OvertimeKind.ELASTIC_PLACEMENT, "13.07", "12.46"),
    ],
)
def test_the_hours_of_a_part_time(
    worker: str, kind: OvertimeKind, coop: str, pmi: str
) -> None:
    """Ten hours on a week of twenty: 20%, or the 10% alone."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=kind)
    assert _paid(f"{_COOP} {worker}", event, 20) == Decimal(coop)
    assert _paid(f"{_PMI} {worker}", event, 20) == Decimal(pmi)


@pytest.mark.parametrize(
    ("worker", "overtime", "saturday"),
    [
        (f"{_COOP} 7 impiegato", "227.66", "10.79"),
        (f"{_COOP} 7Q quadro", "240.92", "11.42"),
        (f"{_PMI} 7 impiegato", "211.56", "10.03"),
        (f"{_PMI} 7 quadro quadro", "211.56", "10.03"),
        (f"{_COOP} 5 impiegato cash_handler_with_error_liability", "176.43", "8.36"),
        (f"{_PMI} 5 impiegato laureato_tecnico_amministrativo", "174.63", "8.28"),
        (f"{_PMI} 5 impiegato direttivo_senza_limitazione_orario", "168.27", "9.97"),
    ],
)
def test_the_allowances_in_the_hour(worker: str, overtime: str, saturday: str) -> None:
    """The function allowance of the coops counts, the cash does not."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=OvertimeKind.WEEKDAY)
    sixth = HolidayWorkEvent(
        date(2026, 3, 14), hours=_EIGHT, kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    assert _paid(worker, event) == Decimal(overtime)
    assert _paid(worker, sixth) == Decimal(saturday)


def test_the_sum_agreed_with_a_manager_of_the_coops() -> None:
    """Art. 82: 300.00 by accord, n. 6 of art. 80, not in the overtime hour."""
    agreed = SecondLevelElement(
        code="indennita_direttivo",
        monthly=Decimal(300),
        agreement=SecondLevelAgreement.COMPANY,
        valid_from=date(2025, 1, 1),
    )
    who = f"{_COOP} 5 impiegato"
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=OvertimeKind.WEEKDAY)
    plain = building_payslip(who, elements=(agreed,))
    paid = building_payslip(who, elements=(agreed,), events=(event,))
    assert plain.period_gross - building_payslip(who).period_gross == Decimal(300)
    assert paid.period_gross - plain.period_gross == Decimal("176.43")
