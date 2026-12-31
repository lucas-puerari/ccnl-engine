"""Local Authorities, CCNL 2022-2024 Arts. 30, 33 and 36, PDF pp. 42, 44-45, 50-51.

The 2025-2027 Arts. 28 and 32 (PDF pp. 36, 42-43) retain the protected
therapy and medical visit formulas. The March 2026 Istruttore earns
2,019.63 salary plus 32.06 compartment allowance. One day is 78.91
including the allowance, and the ordinary first-day cut is 32.06/26 = 1.23.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import MedicalVisitEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")

_MARCH = date(2026, 3, 2)


def _run(
    event: SicknessEpisode | MedicalVisitEvent, day: date = _MARCH
) -> PeriodResult:
    """Use the local Istruttore's fixed-pay chain.

    Returns:
        The payslip for the month of the event.
    """
    return commercio_run(
        event,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        month=day.month,
    )


def _amounts(result: PeriodResult, kind: str) -> list[Decimal]:
    """Return the absence postings for the requested item kind.

    Returns:
        The amounts of items with that kind.
    """
    return [item.amount for item in result.pay_items if item.kind == kind]


@pytest.mark.parametrize(
    ("day_index", "paid", "gross"),
    [(270, "78.91", "2051.69"), (540, "39.46", "2012.24"), (541, None, "1972.78")],
    ids=["last-full-day", "last-half-pay-day", "unpaid-extension"],
)
def test_ordinary_sickness_boundaries(
    day_index: int, paid: str | None, gross: str
) -> None:
    """Art. 36(11), p. 51: round the day quota, then pay the band share."""
    result = _run(
        SicknessEpisode("ordinary", _MARCH - timedelta(days=day_index - 1), _MARCH)
    )
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert _amounts(result, "sickness_item") == (
        [] if paid is None else [Decimal(paid)]
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal(gross)


@pytest.mark.parametrize("day", [_MARCH, date(2026, 11, 2)], ids=["art-30", "art-28"])
def test_certified_therapy_pays_full_even_at_the_ordinary_cutoff(day: date) -> None:
    """Day 541 would pay zero; certified therapy instead pays the full 78.91."""
    event = SicknessEpisode(
        "certified-therapy",
        day - timedelta(days=540),
        day,
        excluded_comporto_days=(day,),
    )
    result = _run(event, day)
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert _amounts(result, "sickness_item") == [Decimal("78.91")]
    assert gross_before_public_tfr(result, paid=True) == Decimal("2051.69")
    assert not any(i.code == "sickness_beyond_comporto" for i in result.issues)


def test_hourly_visit_keeps_the_compartment_allowance() -> None:
    """A two-hour visit spends the last two hours and cuts no monthly pay."""
    result = _run(MedicalVisitEvent(_MARCH, hours=Decimal(2), used_hours=Decimal(16)))
    assert any(d.reason_code == "medical_visit_hourly" for d in result.decisions)
    assert not any(i.code.startswith("medical_visit_hours_") for i in result.issues)
    assert gross_before_public_tfr(result, paid=True) == Decimal("2051.69")


def test_full_day_visit_loses_one_accessory_quota() -> None:
    """A 7.2-hour day leaves 2,051.69 - 78.91 + 77.68 = 2,050.46."""
    result = _run(
        MedicalVisitEvent(_MARCH, daily_hours=Decimal("7.2"), used_hours=Decimal(10))
    )
    assert any(d.reason_code == "medical_visit_daily" for d in result.decisions)
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert _amounts(result, "sickness_item") == [Decimal("77.68")]
    assert gross_before_public_tfr(result, paid=True) == Decimal("2050.46")
