"""Railway agreement of 22 May 2025, arts. 75-84 (PDF pp. 124-134): amounts by day.

Level C2 from June 2026 has 2,074.62 and 64.00 of professional pay, 2,138.62: an
hour of 1/160 is 13.3664.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    DocumentedRefund,
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    StandbyEvent,
    StandbyKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.agens_cases import added, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.working_time.travel.relocation.models import (
        RelocationScope,
    )

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")
_DAY = date(2026, 9, 8)
_HALF = {
    "weekly_hours": WeeklyHours(Decimal(19)),
    "full_time_weekly_hours": WeeklyHours(Decimal(38)),
}


@pytest.mark.parametrize(
    ("day", "service", "paid"),
    [
        (date(2026, 9, 6), None, "23.50"),
        (date(2026, 9, 6), "up_to_two_hours", "11.75"),
        (date(2026, 4, 5), "easter", "65.00"),
        (date(2026, 4, 5), "easter_up_to_two_hours", "32.50"),
    ],
    ids=["sunday", "sunday-two-hours", "easter", "easter-two-hours"],
)
def test_work_on_a_sunday(day: date, service: str | None, paid: str) -> None:
    """Art. 76 points 1-3 (p. 124): 23.50 and 65.00, 50% up to two hours."""
    event = HolidayWorkEvent(day, kind=HolidayWorkKind.SUNDAY, shifts=1)
    if service is not None:
        event = HolidayWorkEvent(
            day, kind=HolidayWorkKind.SUNDAY, shifts=1, service=service
        )

    assert added("C2", day.month, events=(event,)) == Decimal(paid)


@pytest.mark.parametrize(
    ("kind", "days", "calls", "paid"),
    [
        (StandbyKind.WORKED_DAY, 5, 0, "70.00"),
        (StandbyKind.REST_DAY, 1, 0, "32.00"),
        (StandbyKind.HOLIDAY, 1, 0, "58.00"),
        (StandbyKind.WORKED_DAY, 1, 2, "54.00"),
    ],
    ids=["working-days", "rest-day", "christmas", "two-calls"],
)
def test_a_day_on_call(kind: StandbyKind, days: int, calls: int, paid: str) -> None:
    """Art. 79 points 5.1 and 5.2 (p. 131): 14.00, 32.00, 58.00 and 20.00 a call."""
    event = StandbyEvent(_DAY, kind=kind, quantity=Decimal(days), calls=calls)

    assert added(events=(event,)) == Decimal(paid)


@pytest.mark.parametrize(
    ("code", "role", "level", "days", "paid"),
    [
        ("MANEGGIO_DENARO", "cash_handling", "C2", "20", "44.00"),
        ("SOSTANZE_NOCIVE_INTEGRALE", "toxic_full_protection", "C2", "5", "55.00"),
        ("SOSTANZE_NOCIVE", "toxic_normal_protection", "C2", "10", "14.00"),
        ("GALLERIA", "tunnel_work", "C2", "10", "17.00"),
        ("SOTTERRANEO", "underground_work", "C2", "10", "10.00"),
        ("PERNOTTAZIONE_MOBILE", "mobile_overnight", "B1", "6", "16.80"),
        ("SESTO_GIORNO", "agreed_sixth_day", "C2", "2", "30.00"),
        ("MULTIPERIODALE_FINO_3H", "multi_period_up_to_three", "C2", "2", "36.00"),
        ("MULTIPERIODALE_OLTRE_3H", "multi_period_over_three", "C2", "3.8", "136.80"),
        ("ORARIO_SPEZZATO_CDEF", "split_shift", "C2", "10", "113.50"),
        ("ORARIO_SPEZZATO_QAB", "split_shift", "B1", "10", "170.00"),
        ("FLESSIBILITA_DIURNA", "agreed_flexibility_day", "C2", "3", "24.00"),
        ("FLESSIBILITA_NOTTURNA", "agreed_flexibility_night", "C2", "2", "20.00"),
        ("FLESSIBILITA_CUMULO", "agreed_flexibility_combined", "C2", "2", "32.00"),
        ("CHIAMATA_DA_REMOTO", "remote_standby", "C2", "3", "18.00"),
        ("CHIAMATA_DISPONIBILE", "voluntary_call", "C2", "1", "33.00"),
    ],
)
def test_an_amount_for_each_day(
    code: str, role: str, level: str, days: str, paid: str
) -> None:
    """Arts. 75, 79, 80, 82 and 83: the signed amount by the days stated.

    Four weeks over three hours with a day away are 3.8 x 36.00 (art. 83 point 1).
    """
    facts = {"qualifying_presence_days": {code: Decimal(days)}}

    assert added(level, roles={role}, facts=facts) == Decimal(paid)


@pytest.mark.parametrize(
    ("role", "level", "hours", "abroad", "paid"),
    [
        ("infrastructure_line", "C2", 6, False, "4.00"),
        ("infrastructure_line", "C2", 11, False, "4.80"),
        ("infrastructure_line_quadri", "Q1", 6, False, "5.00"),
        ("infrastructure_line_quadri", "Q1", 11, False, "6.00"),
        ("flat_rate_mission", "C2", 24, False, "45.00"),
        ("flat_rate_mission", "C2", 24, True, "58.50"),
        (None, "C2", 14, False, "35.00"),
    ],
    ids=[
        "line",
        "line-over-ten",
        "line-quadro",
        "line-quadro-over-ten",
        "flat",
        "flat-abroad",
        "ordinary-mission",
    ],
)
def test_a_day_out_of_the_workplace(
    role: str | None, level: str, hours: int, abroad: bool, paid: str
) -> None:
    """Art. 77 points 1.1 d, 1.4, 1.5 and 3 (pp. 125-127)."""
    event = TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(hours),
        abroad=abroad,
    )

    roles = set() if role is None else {role}
    assert added(level, events=(event,), roles=roles) == Decimal(paid)


@pytest.mark.parametrize(
    ("service", "paid"),
    [
        ("rotating_24h", "44.00"),
        ("non_cadenced_24h", "49.00"),
        ("two_periods", "26.00"),
    ],
)
def test_twenty_days_of_shifts(service: str, paid: str) -> None:
    """Art. 81 point 1 (pp. 132-133): 2.20, 2.45 and 1.30 a day of presence."""
    event = ShiftWorkEvent(_DAY, kind=ShiftKind.DAY, shifts=20, service=service)

    assert added(events=(event,)) == Decimal(paid)


def _tfr(result: PeriodResult) -> Decimal:
    (item,) = [i for i in result.pay_items if i.kind == "tfr_accrual_item"]
    return item.amount


@pytest.mark.parametrize(
    ("event", "accrued"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "1.38"),
        (
            HolidayWorkEvent(date(2026, 9, 6), kind=HolidayWorkKind.SUNDAY, shifts=1),
            "1.62",
        ),
        (OvertimeEvent(_DAY, hours=Decimal(8)), "-0.63"),
    ],
    ids=["night", "sunday", "overtime"],
)
def test_the_premiums_and_not_the_overtime_are_in_the_tfr(
    event: WorkEvent, accrued: str
) -> None:
    """Art. 84 point 2 (p. 135): art. 75 and art. 76 are listed, art. 74 is not.

    Night 8 x 2.50 = 20.00, / 13.5 less 0.5% of the contribution: 1.48 - 0.10.
    Sunday 23.50: 1.74 - 0.12.  Overtime 126.18: only the 0.5%, 0.63.
    """
    change = _tfr(run(events=(event,))) - _tfr(run())

    assert change == pytest.approx(Decimal(accrued), abs=Decimal("0.01"))


@pytest.mark.parametrize(
    ("level", "roles", "kind", "paid"),
    [
        ("C2", (), OvertimeKind.SUPPLEMENTARY, "58.81"),
        ("C2", (), OvertimeKind.WEEKDAY, "63.09"),
        ("C2", (), OvertimeKind.ELASTIC_PLACEMENT, "2.59"),
        ("C2", (), OvertimeKind.ELASTIC_INCREASE, "56.14"),
        ("B1", ("train_driver",), OvertimeKind.ELASTIC_PLACEMENT, "2.86"),
    ],
    ids=["supplementary", "over-the-limit", "moved", "added", "moved-driver"],
)
def test_four_hours_of_a_part_timer(
    level: str, roles: tuple[str, ...], kind: OvertimeKind, paid: str
) -> None:
    """Art. 20 points 5-7 (p. 28) and 20 (p. 29), 19 hours a week out of 38.

    4 x 13.3664 x 1.10 and x 1.18; the 5% is of the minimum and the increments
    alone: 4 x 2,074.62 / 160 x 5% and 4 x 2,286.99 / 160 x 5%.  Hours
    added are paid with it: 4 x 13.3664 x 1.05.
    """
    event = OvertimeEvent(_DAY, hours=Decimal(4), kind=kind)

    got = added(
        level,
        events=(event,),
        roles=roles,
        worker=_HALF,
    )

    assert got == Decimal(paid)


def test_half_the_hours_have_half_the_pay() -> None:
    """Art. 20 (p. 27), 19 hours out of 38: (2,074.62 + 64.00) / 2 = 1,069.31."""
    result = run(worker=_HALF)

    assert result.period_gross == Decimal("1069.31")


def test_the_hours_of_a_quadro_of_2012() -> None:
    """Art. 28 point 4 (p. 76): beyond six hours a month, nine hours pay three.

    Q1 3 x (2,826.07 + 329.02) / 160 x 1.18 = 69.81; the caller takes off the six.
    """
    event = OvertimeEvent(_DAY, hours=Decimal(3))

    assert added("Q1", events=(event,)) == Decimal("69.81")


def test_the_hours_of_a_train_driver_beyond_the_month() -> None:
    """Art. 28 point 3.2 (p. 76): the hour and "la maggiorazione convenzionale del 20%".

    Six hours at (2,286.99 + 208.96) / 160 x 1.20 = 112.32.
    """
    event = OvertimeEvent(_DAY, hours=Decimal(6), kind=OvertimeKind.MULTIWEEK)

    paid = added("B1", events=(event,), roles={"train_driver"})
    assert paid == Decimal("112.32")


def _away(
    service: str, days: int, hours: str, *, abroad: bool = False
) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        _DAY,
        days=days,
        outside_municipality=True,
        meals_lodging="none",
        hourly_service=service,
        mission_hours=Decimal(hours),
        abroad=abroad,
    )


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (_away("residence_absence", 16, "80"), "128.00"),
        (_away("residence_absence", 16, "80.5"), "128.00"),
        (_away("residence_absence", 16, "80.6"), "129.60"),
        (_away("residence_absence_with_rest", 12, "60"), "156.00"),
        (_away("night_escort", 10, "90"), "90.00"),
        (_away("residence_absence", 5, "20", abroad=True), "40.00"),
        (_away("residence_absence_with_rest", 3, "20", abroad=True), "64.00"),
        (_away("night_escort", 7, "20", abroad=True), "32.00"),
    ],
    ids=[
        "no-rest",
        "half-an-hour",
        "over-half-an-hour",
        "with-rest",
        "escort",
        "no-rest-abroad",
        "with-rest-abroad",
        "escort-abroad",
    ],
)
def test_the_hours_away_from_the_residence(
    event: TravelAllowanceEvent, paid: str
) -> None:
    """Art. 77 points 2.1-2.4 (pp. 126-127): by the hour, exempt as a trasferta."""
    roles = {"train_driver"}
    net = run("B1", events=(event,), roles=roles).period_net

    assert added("B1", events=(event,), roles=roles) == Decimal(paid)
    assert net - run("B1", roles=roles).period_net == Decimal(paid)


@pytest.mark.parametrize(
    ("scope", "alone", "family"),
    [
        ("province", "3376.49", "3901.49"),
        ("region", "3901.49", "7277.99"),
        ("next_region", "7277.99", "13505.97"),
        ("further", "11704.48", "21308.96"),
    ],
)
def test_the_allowance_of_a_transfer(
    scope: RelocationScope, alone: str, family: str
) -> None:
    """Art. 78 points 1 b, 1 c and 2 (p. 128), C2 at 2,138.62.

    Days of 35.00: 15, 30, 45 or 90 alone, 30, 45, 60 or 120 with the family.  Months:
    4/3 (2,851.49), doubled out of the province with the family, doubled for all to
    the next region and tripled beyond, 8/3, 16/3, 4 and 8.
    """
    for dependants, paid in ((0, alone), (1, family)):
        event = TravelAllowanceEvent(
            _DAY,
            days=1,
            outside_municipality=True,
            meals_lodging="none",
            relocation=True,
            relocation_scope=scope,
            dependants=dependants,
        )
        assert added(events=(event,)) == Decimal(paid)


@pytest.mark.parametrize(
    "code", ["transfer_costs", "transfer_lease_and_utilities", "transfer_housing"]
)
def test_the_documented_costs_of_a_transfer(code: str) -> None:
    """Art. 78 points 1 a, 6 and 7 (pp. 128-129): refunded as the caller approves."""
    refund = DocumentedRefund(code, Decimal(350), Decimal(0))
    event = TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        documented_refund=refund,
    )

    assert added(events=(event,)) == Decimal("350.00")
