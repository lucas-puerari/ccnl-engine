"""Medical-visit leave under four 2024 sections of the signed agreement.

School art. 69 pp. 85-86; university art. 101 pp. 119-120; research
art. 130 pp. 154-155; AFAM art. 170 pp. 199-200. An hourly visit keeps
fixed and accessory pay; a whole day loses the first-ten-day accessory
share. The 18-hour cap depends on previous employer leave-bank hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import MedicalVisitEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 2)


def _run(ccnl: str, level: str, event: MedicalVisitEvent) -> PeriodResult:
    return commercio_run(
        event,
        ccnl_id=ccnl,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
    )


def _paid(result: PeriodResult, kind: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


def _check(ccnl: str, level: str, deducted: str, returned: str) -> None:
    daily = _run(
        ccnl,
        level,
        MedicalVisitEvent(_DAY, used_hours=Decimal(12), daily_hours=Decimal(6)),
    )
    hourly = _run(ccnl, level, MedicalVisitEvent(_DAY, Decimal(2), Decimal(12)))
    assert _paid(daily, "absence_deduction") == Decimal(deducted)
    assert _paid(daily, "sickness_item") == Decimal(returned)
    assert _paid(hourly, "absence_deduction") == 0
    assert _paid(hourly, "sickness_item") == 0
    assert hourly.unpaid_absence_deduction == 0
    assert not any(i.code.startswith("medical_visit_hours_") for i in hourly.issues)


@pytest.mark.census("istruzione-ricerca-aran")
def test_school_daily_and_hourly_ata_visit() -> None:
    """2024 art. 69(1,3,6), p. 85: 97.80/30 = EUR 3.26 lost per day."""
    _check("istruzione-ricerca-aran", "ASSISTENTE", "59.54", "56.28")


@pytest.mark.census("afam-aran")
def test_afam_daily_and_hourly_visit() -> None:
    """2024 art. 170(1,3,6), pp. 199-200: 126.98/30 = EUR 4.23."""
    _check("afam-aran", "ASSISTENTE", "62.08", "57.85")


@pytest.mark.census("enti-ricerca-aran")
def test_research_daily_and_hourly_visit() -> None:
    """2024 art. 130(1,3,6), pp. 154-155: 124.26/30 = EUR 4.14."""
    _check("enti-ricerca-aran", "III", "108.17", "104.03")


@pytest.mark.census("universita-aran")
def test_university_daily_and_hourly_visit() -> None:
    """2024 art. 101(1,3,6), pp. 119-120: 182.26/30 = EUR 6.08."""
    _check("universita-aran", "COLLABORATORE", "71.08", "65.00")
