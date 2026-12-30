"""Pulizia artigianato: the extra hours of the part-timers.

- CCNL of 18 September 2014, art. 26 (p. 16): the supplementary work takes 22%
  of the "retribuzione tabellare", and counts for the TFR; past 8 hours a day
  or 40 a week the hours are overtime.  Renewal of 17 December 2025, p. 4: 25%.
- Renewal of 27 October 2022, art. 25 d) (p. 9): the hours moved or added under
  an elastic clause take 10% of the "retribuzione oraria globale di fatto", 15%
  with the notice shortened by an emergency.
- Art. 25 h) (p. 10): the hour is the full-time monthly pay over 173.

By hand, level 5 in March 2026, 20 hours of 40, three increments: the full pay
is 1,304.97 + 51.12 + 88.17 = 1,444.26, an hour 8.3483; the tabellare of an hour
1,304.97 / 173 = 7.5432.  Ten hours:

- supplementary: 83.4832 + 25% x 75.4318 = 102.34;
- moved: 10% x 83.4832 = 8.35, 15% = 12.52;
- added: 83.4832 + 8.3483 = 91.83, 83.4832 + 12.5225 = 96.01.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"


def _run(kind: OvertimeKind) -> PeriodResult:
    return commercio_run(
        OvertimeEvent(date(2026, 3, 10), hours=Decimal(10), kind=kind),
        ccnl_id=_ID,
        level_code="5",
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )


@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (OvertimeKind.SUPPLEMENTARY, "102.34"),
        (OvertimeKind.ELASTIC_PLACEMENT, "8.35"),
        (OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE, "12.52"),
        (OvertimeKind.ELASTIC_INCREASE, "91.83"),
        (OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "96.01"),
    ],
    ids=["supplementary", "moved", "moved-soon", "added", "added-soon"],
)
def test_ten_extra_hours(kind: OvertimeKind, paid: str) -> None:
    """Ten hours of a half-timer."""
    assert amounts(_run(kind), "2026-03-regular_evt0") == [Decimal(paid)]


def test_the_supplementary_hours_count_for_the_tfr() -> None:
    """102.34 / 13.5 = 7.58, less 0.50% of the 19 euros added to the INPS base.

    With the ten hours paid as supplementary the INPS minimum is on 96.67
    hours: 96.67 x 8.72 = 842.93, base 843 instead of 824.
    """
    more = tfr_quota(_run(OvertimeKind.SUPPLEMENTARY)) - tfr_quota(
        _run(OvertimeKind.WEEKDAY)
    )

    assert more == Decimal("7.48")


@pytest.mark.parametrize(
    ("day", "rate"), [(date(2025, 12, 16), "0.22"), (date(2025, 12, 17), "0.25")]
)
def test_the_supplementary_rate_grows_with_the_renewal(day: date, rate: str) -> None:
    """22% to the day before the signature of 17 December 2025."""
    work = load_ccnl(_ID).work_rules
    assert work is not None
    assert work.time_supplements is not None
    band = next(
        b
        for b in work.time_supplements.overtime_bands
        if "supplementare" in b.applies_to_kinds
    )

    assert band.rate.value_at(day) == Decimal(rate)
