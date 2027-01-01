"""Confimi Art. 48 bis: the employer completes the normal pay of exam hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid


@pytest.mark.census("metalmeccanico-confimi-pmi")
@pytest.mark.parametrize(
    ("day", "supplement"), [(5, "0"), (6, "44.65")], ids=["before", "after"]
)
def test_confimi_medical_permit(day: int, supplement: str) -> None:
    """The EUR 93.13 quota receives EUR 48.48 from INPS plus any top-up."""
    event = DisabilityPermitEvent(
        (),
        (LeaveHours(date(2026, 8, day), Decimal(8)),),
        kind=InsuredPermitKind.MEDICAL,
        permit_base_pay=InpsSicknessBase(Decimal("1969.25"), Decimal(0), paid_days=26),
    )
    result = commercio_run(
        event,
        month=8,
        ccnl_id="metalmeccanico-confimi-pmi",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    assert paid(result, "_abshours") == Decimal("93.13")
    assert paid(result, "_inpshours") == Decimal("48.48")
    assert paid(result, "_intg") == Decimal(supplement)
