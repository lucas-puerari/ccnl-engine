"""School fixed-term sickness protections in the signed texts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MedicalVisitEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")

_LONG = "school_annual_or_june_appointment"
_SHORT = "school_short_appointment"
_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("role", "end", "pay"),
    [
        (_LONG, date(2026, 6, 30), "1603.39"),
        (_SHORT, date(2026, 4, 30), "1514.59"),
    ],
)
def test_therapy_day_and_hourly_visit(role: str, end: date, pay: str) -> None:
    """Arts. 35(1,11), 69(1,3-4), pp. 56-57, 87; 2007 art. 17(9), p. 28.

    Certified therapy keeps the whole 1,514.59 base plus any due CIA.
    An ATA visit of two hours after sixteen used reaches the 18-hour cap.
    The short appointment's deduction is 1,514.59 / 156 x 2 x 0.50 = 9.71.
    """
    common = {
        "ccnl_id": "istruzione-ricerca-aran",
        "level_code": "COLLABORATORE_SCOLASTICO",
        "category": WorkerCategory.OPERAIO,
        "roles": frozenset({role}),
        "contract_type": FixedTerm(
            naspi_exclusion=NaspiExclusion.PUBLIC_ADMINISTRATION
        ),
        "employment_period": EmploymentPeriod(date(2025, 9, 1), end),
    }
    therapy = commercio_run(
        SicknessEpisode(
            "therapy", _DAY, _DAY, serious_illness=True, excluded_comporto_days=(_DAY,)
        ),
        **common,
    )
    assert gross_before_public_tfr(therapy, paid=True) == Decimal(pay)
    visit = commercio_run(MedicalVisitEvent(_DAY, Decimal(2), Decimal(16)), **common)
    assert visit.unpaid_absence_deduction == (Decimal("9.71") if role == _SHORT else 0)
    notices = [i.code for i in visit.issues if i.code.startswith("medical_visit_")]
    assert notices == (["medical_visit_hourly_rate_reading"] if role == _SHORT else [])
    assert [
        d.inputs["hours_limit"]
        for d in visit.decisions
        if d.reason_code == "medical_visit_hourly"
    ] == [Decimal(18)]
    excessive = commercio_run(
        MedicalVisitEvent(_DAY, Decimal("2.01"), Decimal(16)), **common
    )
    assert any(i.code == "medical_visit_hours_exceeded" for i in excessive.issues)
