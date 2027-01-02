"""Formazione professionale Annexes 12 and 13, pay by training year.

Annex 13 (CCNL 2024-2027, PDF pp. 178 and 181), shares of the tabellare of the
level: first level "Primo anno 50%", then 55%; third level 70%, 80%, 90% and
"Eventuale quarto anno [...] 100%", and "la percentuale retributiva di
ingresso non può essere inferiore a quella percepita al termine
dell'apprendistato professionalizzante".  Level IV, 1,975.16 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE


@pytest.mark.census("formazione-professionale")
@pytest.mark.parametrize(
    ("level", "months", "gross"),
    [
        ("I", 0, "1145.19"),
        ("I", 11, "1145.19"),
        ("I", 12, "1226.99"),
        ("I", 23, "1226.99"),
        ("I", 24, "1308.79"),
        ("I", 35, "1308.79"),
        ("I", 36, "1635.99"),
        ("VI", 0, "1632.00"),
        ("VI", 12, "1748.57"),
        ("VI", 24, "1865.14"),
        ("VI", 36, "2331.43"),
        ("VII", 0, None),
    ],
)
def test_tabellare_share_by_training_year(
    level: str, months: int, gross: str | None
) -> None:
    """The tabellare is reduced only in the first six permissible levels."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    request = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="formazione-professionale",
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            contract_type=Apprentice(months, hired_on_unemployment_benefit=False),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EMPLOYER,
        facts=PeriodFacts(),
    )
    if gross is None:
        with pytest.raises(OutOfScopeError):
            ENGINE.calculate_period(request)
    else:
        assert ENGINE.calculate_period(request).period_gross == Decimal(gross)


_WORK = DualHours(Decimal(0), Decimal(0), Decimal(156))
_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_THIRD = ApprenticeshipProgramme.THIRD_LEVEL


@pytest.mark.census("formazione-professionale")
@pytest.mark.parametrize(
    ("programme", "months", "prior", "gross"),
    [
        (_FIRST, 0, None, "987.58"),
        (_FIRST, 11, None, "987.58"),
        (_FIRST, 12, None, "1086.34"),
        (_THIRD, 35, None, "1777.64"),
        (_THIRD, 36, None, "1975.16"),
        (_THIRD, 0, None, "1382.61"),
        (_THIRD, 0, "0.60", "1382.61"),
        (_THIRD, 0, "0.85", "1678.89"),
    ],
    ids=[
        "first-year-one",
        "first-month-11",
        "first-year-two",
        "third-year-three",
        "third-year-four",
        "third-entry",
        "third-prior-below",
        "third-prior-above",
    ],
)
def test_dual_share_of_the_tabellare(
    programme: ApprenticeshipProgramme, months: int, prior: str | None, gross: str
) -> None:
    """A month of work hours only: the share of the year on 1,975.16."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="formazione-professionale",
                level_code="IV",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Apprentice(
                    months,
                    programme=programme,
                    hours=_WORK,
                    prior_rate=None if prior is None else Decimal(prior),
                ),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
        )
    )

    assert result.period_gross == Decimal(gross)
