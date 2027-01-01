"""Hand oracle: first- and third-level apprentices of the Industria alimentare.

FLAI text of the CCNL 2023-2027 (sha256 11792ad3…), art. 21 B and C (PDF
pp. 56 and 58). June 2026: level 3A T.E.M. on p. 116 comprises base
1,746.84, contingenza 525.83 and E.D.R. 10.33; I.A.R. is 95.26.

- First level, qualifica, second school year: 55% of T.E.M. and I.A.R. at
  the conventional level 3A on the work hours, 20% on the training at the
  employer, nothing on the school hours.  60 school, 20 training and 80
  work hours: (80 x 0.55 + 20 x 0.20) / 160 = 0.30 of T.E.M. and I.A.R.;
  by component that gives 524.05, 157.75, 3.10 and 28.58.
- Third level, programme of 24 months: two levels below the destination in
  the first half, one below in the second; one below in a programme of at
  most 12 months.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_HOURS = DualHours(Decimal(60), Decimal(20), Decimal(80))


def _first(**facts: object) -> Apprentice:
    return Apprentice(9, programme=_FIRST, **facts)  # type: ignore[arg-type]


def _period_input(apprentice: Apprentice) -> PeriodInput:
    hired = date(2025, 9, 1)
    return PeriodInput(
        run=PayrollRun.regular(2026, 6),
        payment_date=date(2026, 6, 27),
        employment=Employment(
            ccnl_id="alimentari-federalimentare",
            level_code="3",
            contract_type=apprentice,
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            category=WorkerCategory.OPERAIO,
        ),
        employer=EmployerProfile(headcount=Headcount(60), subsector="carni"),
    )


def test_a_period_of_a_first_level_apprentice() -> None:
    """The run posts all components of the weighted T.E.M. and I.A.R."""
    apprentice = _first(track="qualifica", school_year=2, hours=_HOURS)
    result = PayrollEngine.bundled().calculate_period(_period_input(apprentice))
    pay = {i.item_id: i.amount for i in result.pay_items}
    assert pay["base_salary_2026-06-regular"] == Decimal("524.05")
    assert pay["allowance_IAR_2026-06-regular"] == Decimal("28.58")
    assert pay["allowance_CONTINGENZA_2026-06-regular"] == Decimal("157.75")
    assert pay["allowance_EDR_2026-06-regular"] == Decimal("3.10")


def test_a_regular_run_records_no_dual_limitation() -> None:
    """The settlement hours concern the final settlement only."""
    apprentice = _first(track="qualifica", school_year=2, hours=_HOURS)
    result = PayrollEngine.bundled().calculate_period(_period_input(apprentice))
    ids = {lim.id for lim in result.limitations}
    assert "dual_final_settlement_hours" not in ids
    assert "dual_apprenticeship_contributions" not in ids
