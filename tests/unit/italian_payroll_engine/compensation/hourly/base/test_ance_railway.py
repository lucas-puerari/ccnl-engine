"""Edilizia ANCE Art. 21 B: the indennità di cantiere ferroviario.

Level 2 operaio in Milano, March 2026, 160 hours: the Art. 24 point 3 hour
is 11.891850 (minimo 1,307.31 and ex contingenza 516.43 over 173, plus the
indennità territoriale 1.35), the base of 160 hours 1,902.70 and 15% of it
285.405, 285.41, in the TFR base.  The overtime hours are hours worked; the paid
festività are not.  The indennità absorbs the Art. 21 A diaria.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.hourly.base.rules import (
    overtime_worked_hours,
    percentage_due,
)
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    Permanent,
)
from italian_payroll_engine.period.services import bundled_repository

pytestmark = pytest.mark.census("edilizia-ance")

_DAY = date(2026, 3, 10)
_RAIL = frozenset({"armamento_ferroviario"})


def test_a_role_percentage_needs_the_role() -> None:
    """The role gate of a percentage, with unknown roles too."""
    spec = bundled_repository().load_ccnl("edilizia-ance").parameters.hourly_pay
    assert spec is not None
    (rail,) = [p for p in spec.percentages if p.code == "CANTIERE_FERROVIARIO"]

    assert percentage_due(rail, Permanent(), _DAY, _RAIL)
    assert not percentage_due(rail, Permanent(), _DAY, frozenset({"caposquadra"}))
    assert not percentage_due(rail, Permanent(), _DAY, None)
    assert rail.worked_hours_only
    assert rail.role == "armamento_ferroviario"


@pytest.mark.parametrize(
    ("events", "hours"),
    [
        pytest.param(
            (
                OvertimeEvent(_DAY, Decimal(3)),
                OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.ELASTIC_PLACEMENT),
                TravelAllowanceEvent(_DAY, 1, True, "none"),
            ),
            Decimal(3),
            id="only-overtime-beyond-normal-hours",
        ),
        pytest.param((), Decimal(0), id="no-events"),
    ],
)
def test_the_overtime_worked_beyond_the_paid_hours(
    events: tuple[OvertimeEvent | TravelAllowanceEvent, ...], hours: Decimal
) -> None:
    """Overtime hours count, the premium-only kinds and other events do not."""
    found = overtime_worked_hours(events)

    assert isinstance(found, Decimal)
    assert found == hours
