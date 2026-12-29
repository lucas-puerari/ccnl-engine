"""Polizia di Stato: overtime paid per hour by qualifica.

D.P.R. 53/2025 art. 6 (from 1 January 2024) and D.P.R. 226/2026 art. 6
(from 1 January 2025, 2026 and 2027): "misure orarie del compenso per il
lavoro straordinario", feriale / notturno o festivo / notturno festivo.
Agente 2024: 12.03 / 13.62 / 15.71; 2025: 12.37 / 13.99 / 16.14; 2026:
12.64 / 14.30 / 16.50; 2027: 12.77 / 14.45 / 16.67.  Commissario capo
2026: 18.07 / 20.44 / 23.58.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

_POLICE = load_ccnl("forze-polizia-ordinamento-civile")


@pytest.mark.census("forze-polizia-ordinamento-civile")
@pytest.mark.parametrize(
    ("level", "day", "kind", "amount"),
    [
        ("AGENTE", date(2024, 6, 3), OvertimeKind.WEEKDAY, "12.03"),
        ("AGENTE", date(2025, 6, 3), OvertimeKind.NIGHT, "13.99"),
        ("AGENTE", date(2026, 6, 3), OvertimeKind.HOLIDAY, "14.30"),
        ("AGENTE", date(2026, 6, 3), OvertimeKind.REST_DAY, "14.30"),
        ("AGENTE", date(2027, 6, 3), OvertimeKind.NIGHT_HOLIDAY, "16.67"),
        ("COMM_CAPO", date(2026, 6, 3), OvertimeKind.WEEKDAY, "18.07"),
        ("COMM_CAPO", date(2026, 6, 3), OvertimeKind.NIGHT_HOLIDAY, "23.58"),
        ("SOV_CAPO_4A", date(2025, 6, 3), OvertimeKind.NIGHT, "16.71"),
    ],
)
def test_the_amount_of_the_qualifica_is_paid_per_hour(
    level: str, day: date, kind: OvertimeKind, amount: str
) -> None:
    """Three hours at the amount of the qualifica, multiplier 1."""
    event = OvertimeEvent(day, Decimal(3), Decimal("99.00"), None, kind)
    bands = CCNLOvertimeBands.of(_POLICE, day.year, level)
    rate = resolve_overtime_rate(event, bands)
    paid = rate.paid(event)
    assert (paid.hourly_rate, paid.multiplier) == (Decimal(amount), Decimal(1))
    assert paid.hours * Decimal(amount) == Decimal(amount) * 3
