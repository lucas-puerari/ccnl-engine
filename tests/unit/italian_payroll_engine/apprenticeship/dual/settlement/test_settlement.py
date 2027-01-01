"""Hand oracle: the final settlement of a first- or third-level apprentice.

Industria alimentare, CCNL 2023-2027 art. 21 B and C (FLAI text sha256
11792ad3…), June 2026.  The employment runs from 1 September 2025 to 30
June 2026: the June run pays the month and the ratei of the thirteenth,
6/12 of January to June.

- Month: 60 school, 20 training and 80 work hours, (80 x 0.55 + 20 x 0.20)
  / 160 = 0.30 of 3A base, contingenza, E.D.R. and I.A.R.:
  524.05 + 157.75 + 3.10 + 28.58.
- Ratei: 100 work hours over the period, 0.55: 960.76 + 289.21 + 5.68 +
  52.39. The thirteenth's 6/12, rounded per element, is
  480.38 + 144.61 + 2.84 + 26.20 = 654.03. At the month's hours it would
  be 262.03 + 78.88 + 1.55 + 14.29 = 356.75.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.apprenticeship.dual.settlement.rules import ratei_apprentice
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.interchange.request.serializers import (
    request_from_json,
    request_to_json,
)
from italian_payroll_engine.seniority.inputs import SeniorityPromotion

_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_MONTH = DualHours(Decimal(60), Decimal(20), Decimal(80))
_WORK = DualHours(Decimal(0), Decimal(0), Decimal(100))
_HIRED = date(2025, 9, 1)


def _input(
    apprentice: Apprentice, level: str = "3", promoted_from: str | None = None
) -> PeriodInput:
    seniority = SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS)
    if promoted_from is not None:
        promotion = SeniorityPromotion(date(2026, 6, 16), promoted_from)
        seniority = replace(seniority, promotion=promotion)
    return PeriodInput(
        run=PayrollRun.regular(2026, 6),
        payment_date=date(2026, 6, 27),
        employment=Employment(
            ccnl_id="alimentari-federalimentare",
            level_code=level,
            contract_type=apprentice,
            employment_period=EmploymentPeriod(_HIRED, date(2026, 6, 30)),
            seniority=seniority,
            pension_fund=NoPensionFund(),
            category=WorkerCategory.OPERAIO,
        ),
        employer=EmployerProfile(headcount=Headcount(60), subsector="carni"),
    )


def _qualifica(ratei_hours: DualHours | None) -> Apprentice:
    return Apprentice(
        9,
        programme=_FIRST,
        track="qualifica",
        school_year=2,
        hours=_MONTH,
        ratei_hours=ratei_hours,
    )


def test_no_ratei_leave_the_contract_as_it_is() -> None:
    """A run liquidating no ratei, or another contract, reads no ratei hours."""
    assert ratei_apprentice(_qualifica(None), (), "x") is None
    assert ratei_apprentice(Permanent(), (), "x") is None
    professionalising = Apprentice(9)
    assert ratei_apprentice(professionalising, (), "x") is None


def test_the_ratei_hours_are_dual_hours() -> None:
    """Any other value is rejected."""
    with pytest.raises(InvalidInputError, match="ratei_hours"):
        Apprentice(9, programme=_FIRST, ratei_hours=100)  # type: ignore[arg-type]


def test_the_request_keeps_the_ratei_hours() -> None:
    """A stored request reads back the same apprentice."""
    request = _input(_qualifica(_WORK))
    assert request_from_json(request_to_json(request), PeriodInput) == request
