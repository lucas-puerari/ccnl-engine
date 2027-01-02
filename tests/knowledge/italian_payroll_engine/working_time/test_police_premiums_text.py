"""Night, holiday, rest day and turn allowances of the civil police."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    ShiftKind,
    ShiftWorkEvent,
    TravelAllowanceEvent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")
_D = Decimal
_DAY = date(2026, 3, 10)


def _added(
    *events: WorkEvent, month: int = 3, roles: frozenset[str] = frozenset()
) -> Decimal:
    def gross(*claims: WorkEvent) -> Decimal:
        return commercio_run(
            *claims,
            month=month,
            ccnl_id="forze-polizia-ordinamento-civile",
            level_code="AGENTE",
            roles=roles,
        ).paid_gross

    return gross(*events) - gross()


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        pytest.param(NightShiftEvent(_DAY, hours=_D(6)), "25.80", id="night"),
        pytest.param(
            HolidayWorkEvent(date(2026, 4, 25), hours=_D(6), shifts=1),
            "14.00",
            id="holiday",
        ),
        pytest.param(
            HolidayWorkEvent(
                date(2026, 5, 1), hours=_D(6), shifts=1, service="super_holiday"
            ),
            "40.00",
            id="main-holiday",
        ),
        pytest.param(
            HolidayWorkEvent(
                _DAY, hours=_D(6), shifts=1, kind=HolidayWorkKind.REST_DAY
            ),
            "12.00",
            id="rest-day",
        ),
    ],
)
def test_presence_allowances(event: WorkEvent, pay: str) -> None:
    """D.P.R. 57/2022 art. 14 p. 41: 6 x 4.30 = 25.80 and 14.00; art. 10 p. 39: 12.00.

    D.P.R. 164/2002 art. 12 c. 2: 40.00 on 1 May, in place of the 14.00
    (D.P.R. 254/1999 art. 12 c. 2, "in luogo dell'indennità festiva").
    """
    assert _added(event, month=event.event_date.month) == _D(pay)


@pytest.mark.parametrize("kind", [ShiftKind.DAY, ShiftKind.NIGHT], ids=["day", "night"])
@pytest.mark.parametrize(
    ("service", "turns", "pay"),
    [
        ("external_service", 3, "18.00"),
        ("prison_duty", 5, "21.00"),
        ("prison_41bis", 2, "28.00"),
        ("public_order_away", 2, "52.00"),
        ("public_order_local", 2, "26.00"),
        ("cyber", 4, "26.00"),
        ("parachute_service", 2, "30.00"),
        ("mountain_rescue", 3, "18.00"),
        ("risk_group_1", 10, "23.00"),
        ("risk_group_2", 10, "20.00"),
        ("risk_group_3", 10, "15.00"),
        ("risk_group_4", 10, "9.00"),
        ("risk_group_5", 10, "8.00"),
    ],
)
def test_turn_allowances(service: str, turns: int, pay: str, kind: ShiftKind) -> None:
    """Amount of the service times the turns or days stated.

    D.P.R. 164/2002 artt. 9-10: 6.00, 26.00 and 13.00; D.P.R. 53/2025 artt. 10
    and 16 pp. 49-50: 4.20 and 6.50; D.P.R. 57/2022 artt. 15, 19 and 21
    pp. 41-42: 15.00, 14.00 and 6.00; art. 11 c. 1 a p. 39: 2.30 to 0.80.
    """
    event = ShiftWorkEvent(_DAY, kind=kind, shifts=turns, service=service)
    assert _added(event) == _D(pay)


@pytest.mark.parametrize(
    ("service", "hours", "pay"),
    [
        ("dive_air_0_12", 2, "10.00"),
        ("dive_air_13_25", 2, "20.00"),
        ("dive_air_26_40", 2, "40.00"),
        ("dive_air_41_55", 2, "56.00"),
        ("dive_air_56_80", 2, "76.00"),
        ("dive_mix_0_12", 1, "10.00"),
        ("dive_mix_13_25", 1, "15.00"),
        ("dive_mix_26_40", 1, "18.00"),
        ("dive_mix_41_55", 1, "24.00"),
        ("dive_mix_56_80", 1, "30.00"),
        ("dive_mix_81_110", 1, "50.00"),
        ("dive_mix_111_150", 1, "60.00"),
        ("dive_oxygen_0_12", 3, "90.00"),
        ("dive_oxygen_13_25", 3, "60.00"),
        ("dive_saturation", 4, "100.00"),
    ],
)
def test_hours_of_dive(service: str, hours: int, pay: str) -> None:
    """D.P.R. 53/2025 art. 7 p. 49: euro an hour by depth and by gas."""
    event = ShiftWorkEvent(_DAY, kind=ShiftKind.DAY, hours=_D(hours), service=service)
    assert _added(event) == _D(pay)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        pytest.param("prison_41bis", "external_service", id="41bis"),
        pytest.param("public_order_away", None, id="public-order"),
    ],
)
def test_turns_that_are_not_cumulable(first: str, second: str | None) -> None:
    """D.P.R. 57/2022 art. 19 p. 42; D.P.R. 53/2025 art. 9 p. 49.

    The territory control turn (no service, its own role) keeps being out of
    the public order allowance.
    """
    events = [
        ShiftWorkEvent(_DAY, kind=ShiftKind.NIGHT, shifts=1, service=service)
        for service in (first, second)
    ]
    with pytest.raises(InvalidInputError, match="cannot be combined"):
        _added(*events, roles=frozenset({"territory_control"}))


def test_territory_control_during_a_mission() -> None:
    """D.P.R. 53/2025 art. 9 p. 49: cumulable, 10.00 + 12 x 0.40 = 14.80."""
    shift = ShiftWorkEvent(_DAY, kind=ShiftKind.NIGHT, shifts=1)
    mission = TravelAllowanceEvent(_DAY, 1, True, "none", mission_hours=_D(12))
    roles = frozenset({"territory_control"})
    assert _added(shift, mission, roles=roles) == _D("14.80")
