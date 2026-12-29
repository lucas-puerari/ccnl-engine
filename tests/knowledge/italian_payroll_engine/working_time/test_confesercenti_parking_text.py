"""Confesercenti protocol 3, parking (text of 2026, pp. 353-355).

Art. 2 (p. 354): "euro 7,75 per ogni giornata feriale di reperibilità; euro 10,33
per ogni giornata festiva, o di riposo legale", and the time of an intervention
"sarà retribuito come lavoro straordinario".  Three weekdays are 23.25, a week of
six 46.50.  Two weekday hours of a level IV: 1,823.00 / 168 x 1.15 x 2 = 24.96.
Art. 3 (p. 354): the Sunday at 20%, 1,823.00 / 168 x 20% x 8 = 17.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.inputs import HolidayWorkKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_DAY = date(2026, 3, 10)


def _paid(
    event: StandbyEvent | OvertimeEvent | HolidayWorkEvent,
    subsector: str | None = "sosta_parcheggi",
) -> list[Decimal]:
    result = commercio_run(
        event,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        ccnl_id="terziario-confesercenti",
        level_code="IV",
    )
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("kind", "quantity", "amount"),
    [
        (StandbyKind.WORKED_DAY, 3, "23.25"),
        (StandbyKind.HOLIDAY, 1, "10.33"),
        (StandbyKind.REST_DAY, 2, "20.66"),
        (StandbyKind.WEEK, 1, "46.50"),
    ],
)
def test_the_standby_of_art_2(kind: StandbyKind, quantity: int, amount: str) -> None:
    """7.75 a weekday, 10.33 a holiday or a day of rest."""
    assert _paid(StandbyEvent(_DAY, kind, Decimal(quantity))) == [Decimal(amount)]


def test_another_employer_has_no_standby() -> None:
    """The protocol is the only one of the contract that prices it."""
    with pytest.raises(MissingRuleError):
        _paid(StandbyEvent(_DAY, StandbyKind.WORKED_DAY, Decimal(1)), None)


@pytest.mark.census("terziario-confesercenti")
def test_an_intervention_is_overtime() -> None:
    """Two weekday hours at the 15% of art. 152."""
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.WEEKDAY)

    assert _paid(event) == [Decimal("24.96")]


@pytest.mark.census("terziario-confesercenti")
def test_the_sunday_of_art_3() -> None:
    """Eight ordinary Sunday hours at 20%."""
    event = HolidayWorkEvent(
        date(2026, 3, 8), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )

    assert _paid(event) == [Decimal("17.36")]
