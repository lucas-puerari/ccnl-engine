"""Commercio, sosta e parcheggi: protocol 3 art. 2 (2026 text, PDF p. 522).

"Il tempo di effettivo intervento sarà retribuito come lavoro straordinario
secondo la disciplina di cui al CCNL per i dipendenti del terziario": the
sub-sector ``sosta_parcheggi`` has no overtime band of its own, and an
intervention during standby takes the general art. 152 (15% weekday, 30%
on a holiday or a Sunday, 50% at night), as an employer of no sub-sector.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_CCNL = load_ccnl("commercio-confcommercio")
_MONDAY, _SUNDAY = date(2026, 3, 9), date(2026, 3, 8)


def _multiplier(subsector: str | None, kind: OvertimeKind, day: date) -> Decimal:
    ccnl, unknown = with_subsector(_CCNL, subsector, None, level_code="4")
    assert not unknown
    bands = CCNLOvertimeBands.of(ccnl, 2026, "4")
    event = OvertimeEvent(day, Decimal(2), Decimal(10), kind=kind)
    return resolve_overtime_rate(event, bands).multiplier


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("kind", "day"),
    [
        (OvertimeKind.WEEKDAY, _MONDAY),
        (OvertimeKind.HOLIDAY, _MONDAY),
        (OvertimeKind.SUNDAY, _SUNDAY),
        (OvertimeKind.NIGHT, _MONDAY),
    ],
)
def test_an_intervention_is_paid_as_general_overtime(
    kind: OvertimeKind, day: date
) -> None:
    """The parking employer pays each kind as the main sector does."""
    assert _multiplier("sosta_parcheggi", kind, day) == _multiplier(None, kind, day)
    assert _multiplier(None, kind, day) > 1
