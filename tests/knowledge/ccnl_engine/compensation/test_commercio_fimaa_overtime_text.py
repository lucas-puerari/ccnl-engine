"""Commercio, agenti immobiliari: FIMAA protocol arts. 7 and 8 (2026 text, p. 529).

"verranno retribuite con la quota oraria della retribuzione [...] con le
seguenti maggiorazioni": 15% for the hours over the weekly schedule, 30% on
holidays, 30% at night (22-6), 50% at night on a holiday.  An employer of
sub-sector ``agenti_immobiliari`` takes these in place of the general art.
152 (15% then 20% past 48 hours, 50% at night) and, with no exception for
the quadri in art. 8, in place of art. 149 for them too.  An employer that
states no sub-sector keeps the general rule.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.events import OvertimeEvent, OvertimeKind
from ccnl_engine.working_time.overtime.models import CCNLOvertimeBands
from ccnl_engine.working_time.overtime.policies import resolve_overtime_rate
from ccnl_engine.working_time.subsector.rules import with_subsector

_CCNL = load_ccnl("commercio-confcommercio")
_MONDAY, _SUNDAY = date(2026, 3, 9), date(2026, 3, 8)
_FIMAA = "agenti_immobiliari"


def _multiplier(
    subsector: str | None, level: str, kind: OvertimeKind, day: date
) -> Decimal:
    ccnl, unknown = with_subsector(_CCNL, subsector, None, level_code=level)
    assert not unknown
    bands = CCNLOvertimeBands.of(ccnl, 2026, level)
    event = OvertimeEvent(day, Decimal(2), Decimal(10), kind=kind)
    return resolve_overtime_rate(event, bands).multiplier


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "kind", "day", "multiplier"),
    [
        ("4", OvertimeKind.WEEKDAY, _MONDAY, Decimal("1.15")),
        ("4", OvertimeKind.HOLIDAY, _MONDAY, Decimal("1.30")),
        ("4", OvertimeKind.SUNDAY, _SUNDAY, Decimal("1.30")),
        ("4", OvertimeKind.NIGHT, _MONDAY, Decimal("1.30")),
        ("4", OvertimeKind.NIGHT_HOLIDAY, _MONDAY, Decimal("1.50")),
        ("4", OvertimeKind.NIGHT_SUNDAY, _SUNDAY, Decimal("1.50")),
        ("Q", OvertimeKind.WEEKDAY, _MONDAY, Decimal("1.15")),
        ("Q", OvertimeKind.SUNDAY, _SUNDAY, Decimal("1.30")),
    ],
)
def test_the_overtime_of_art_8(
    level: str, kind: OvertimeKind, day: date, multiplier: Decimal
) -> None:
    """Two hours of each kind, at the hourly rate of 10."""
    assert _multiplier(_FIMAA, level, kind, day) == multiplier


@pytest.mark.parametrize(
    ("level", "kind", "multiplier"),
    [
        ("4", OvertimeKind.NIGHT, Decimal("1.50")),
        ("Q", OvertimeKind.WEEKDAY, Decimal(0)),
    ],
)
def test_the_other_employers_keep_the_general_rule(
    level: str, kind: OvertimeKind, multiplier: Decimal
) -> None:
    """No sub-sector stated: the main sector, art. 152 and art. 149."""
    assert _multiplier(None, level, kind, _MONDAY) == multiplier
