"""FEDERDAT servizi fiduciari art. 143: the premiums on ordinary hours.

"lavoro domenicale/festivo: diurno 40% notturno 50% [...] indennità sesto
giorno: diurno/notturno 10%" (CCNL 9 luglio 2026, p. 72; art. 126 of the
2023 text is the same).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.working_time.types import HolidayWorkKind
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req


def _premium(event: HolidayWorkEvent) -> Decimal | None:
    result = calculate_period(
        _req(11, event, slug="vigilanza-privata-federdat-sf", level="D"),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (
        d for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )
    return decision.amount


@pytest.mark.census("vigilanza-privata-federdat-sf")
@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (HolidayWorkKind.NIGHT_SUNDAY, "29.63"),
        (HolidayWorkKind.SATURDAY_SIXTH_DAY, "5.93"),
    ],
)
def test_sunday_night_and_sixth_day_hours(kind: HolidayWorkKind, paid: str) -> None:
    """Level D, November 2026: 1281.43 / 173 = 7.4071 an hour, 8 hours.

    Sunday night 50%: 29.628, 29.63; sixth day 10%: 5.9257, 5.93.
    """
    event = HolidayWorkEvent(date(2026, 11, 8), hours=Decimal(8), kind=kind)
    assert _premium(event) == Decimal(paid)
