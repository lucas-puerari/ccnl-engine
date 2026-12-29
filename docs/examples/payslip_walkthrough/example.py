"""One ordinary month in the Commercio Confcommercio contract.

Every amount in the public payslip guides comes from this calculation.
"""

from decimal import Decimal

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from italian_payroll_engine.inputs import FamilyComposition, Permanent


def amounts() -> dict[str, Decimal]:
    """Return the amounts for the first month of the year.

    Returns:
        The labelled amounts of the January calculation.
    """
    result = (
        PayrollEngine
        .bundled()
        .calculate_competence_year(
            CompetenceYearPlan(
                year=2026,
                employment=Employment(
                    ccnl_id="commercio-confcommercio",
                    level_code="4",
                    contract_type=Permanent(),
                ),
                employer=EmployerProfile(headcount=Headcount(50)),
                default_facts=PeriodFacts(
                    regione="IT-45",  # Emilia-Romagna
                    comune_belfiore="F257",  # Modena
                    family_composition=FamilyComposition(),
                ),
            )
        )
        .period_results[0]
    )
    minimum = next(
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("base_salary_")
    )
    allowance = next(
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("allowance_")
    )
    tfr = next(
        item.amount for item in result.pay_items if item.item_id.startswith("tfr_")
    )
    return {
        "minimum": minimum,
        "fixed allowance": allowance,
        "gross": result.period_gross,
        "worker contributions": result.contribution_breakdown.employee,
        "income tax": result.tax_computation.ordinary_tax,
        "net": result.period_net,
        "employer contributions": result.contribution_breakdown.employer,
        "end-of-employment saving": tfr,
        "employer cost": result.period_employer_cost,
    }


if __name__ == "__main__":
    print("Commercio Confcommercio, level 4, permanent, 50 employees, January 2026")
    print("Location: Modena, Emilia-Romagna; no dependants.")
    for label, amount in amounts().items():
        print(f"{label}: €{amount:.2f}")
