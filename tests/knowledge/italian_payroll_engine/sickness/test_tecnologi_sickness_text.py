"""Technologist sickness: 2008 Art. 35 pp. 28-29; 2024 Arts. 94, 101 (pp. 112, 120).

Sequence Art. 2 PDF p. 4 reserves pay to its tabular table: band 0-5
is EUR 2,878.15 in March 2026. No university Ateneo allowance applies.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from tests.knowledge.italian_payroll_engine.absence import (
    test_tecnologi_paid_leaves_text as paid,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def _take_home_gross(event: WorkEvent) -> Decimal:
    result = paid._run(event)
    return result.period_gross - result.unpaid_absence_deduction


def test_extended_unpaid() -> None:
    """2008 Art. 35(2), p. 28: one approved unpaid day loses 2,878.15/30.

    (2,878.15 - 95.94) x .80 x .025 = 55.64, leaving 2,822.51 period gross.
    """
    result = paid._run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal(1),
            hourly_rate=Decimal("95.93833333333333333333333333"),
            no_pay_due=True,
            suspends_accrual=True,
        )
    )
    assert result.unpaid_absence_deduction == Decimal("95.94")
    assert result.period_gross == Decimal("2822.51")


def test_probation_and_first_ten_days() -> None:
    """2024 Art. 94(3,5) p. 112: five probation sickness days retain tabular.

    Art. 71 D.L. 112/2008 applies only to actual accessory pay:
    2,878.15 / 30 x 5 = 479.69 taken and returned. Less 57.56 gives 2,820.59.
    """
    assert _take_home_gross(
        SicknessEpisode("probation", date(2026, 3, 2), date(2026, 3, 6))
    ) == Decimal("2820.59")


def test_reduced_sickness_bands() -> None:
    """2008 Art. 35(8) p. 28: 90% of 2878.15 = 2590.34.

    At 50%, 2,878.15 / 2 = 1,439.08 (rounding at final amount).
    Full virtual pay x .80 x .025 = 57.56; paid gross is 2,532.78 or 1,381.52.
    """
    assert _take_home_gross(
        SicknessEpisode("long", date(2025, 6, 4), date(2026, 3, 31))
    ) == Decimal("2532.78")
    assert _take_home_gross(
        SicknessEpisode("long", date(2024, 10, 7), date(2026, 3, 31))
    ) == Decimal("1381.52")


def test_protected_therapy() -> None:
    """2008 Art. 35(14), p. 29: six therapy days keep 2,878.15 before reduction.

    2,878.15 x .80 x .025 = 57.56, leaving 2,820.59 paid gross.
    """
    days = tuple(date(2026, 3, n) for n in range(2, 8))
    assert _take_home_gross(
        SicknessEpisode("certified", days[0], days[-1], excluded_comporto_days=days)
    ) == Decimal("2820.59")
