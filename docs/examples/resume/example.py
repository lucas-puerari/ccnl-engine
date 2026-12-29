"""A plan resumed from a stored state pays what the whole year pays.

Commercio level 4, 2026, hired on 1 January.  The year is computed once;
then it is stopped after May, its state stored as JSON and read back, and
resumed: June onwards are the same payments with the same amounts and
states, and the coverage of the resumed totals says they leave out January
to May.  The tredicesima is paid on 24 December, before the ordinary
December run of the 28th.  December paid on 13 January 2027 belongs to the
tax year 2027, which pays the same quattordicesima as the competence year
2027 opened on 2026.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    TaxYearPlan,
    TaxYearResult,
)
from italian_payroll_engine.inputs import (
    ContributionHistory,
    CurrentYearTaxFacts,
    EmployerActivity,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    InailCoverage,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
    stored_closing_state,
    stored_state_from_json,
    stored_state_to_json,
)

engine = PayrollEngine.bundled()
hired = date(2026, 1, 1)
plan = CompetenceYearPlan(
    year=2026,
    employment=Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        contract_type=Permanent(),
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact(0, hired, SenioritySource.EMPLOYER_RECORDS),
        contribution_history=ContributionHistory(date(2005, 3, 1)),
        sector=EmploymentSector.PRIVATE,
        roles=frozenset(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
    ),
    employer=EmployerProfile(
        headcount=Headcount(50),
        activity=EmployerActivity.OTHER,
        provincial_pay_element=False,
        contractual_funds=frozenset({"ebt", "fondo_est"}),
        inail_rate=InailCoverage.NOT_APPLICABLE,
    ),
    default_facts=PeriodFacts(
        regione="IT-88", comune_belfiore="A192", family_composition=FamilyComposition()
    ),
    prior_year=PriorYearTaxFacts(employment_income=Decimal(40_000)),
    current_year=CurrentYearTaxFacts.employment_only(2026, hired),
)

# The whole year, then the plan resumed after May from its stored state.
whole = engine.calculate_competence_year(plan).period_results
text = stored_state_to_json(stored_closing_state(whole[4]))
may = stored_state_from_json(text).state
resumed = engine.calculate_competence_year(replace(plan, opening_state=may))
tail = whole[5:]
assert [r.payment_date for r in resumed.period_results] == [
    r.payment_date for r in tail
]
assert [r.period_net for r in resumed.period_results] == [r.period_net for r in tail]
assert resumed.closing_state == whole[-1].closing_state
# The resumed totals hold June onwards only: the coverage says so.
assert not engine.calculate_competence_year(plan).coverage.is_partial
assert resumed.coverage.is_partial
assert [p.payment_date for p in resumed.coverage.assessed] == [
    r.payment_date for r in tail
]
print(f"Resumed after May: {len(tail)} payments, net {sum(r.period_net for r in tail)}")

# The tredicesima on 24 December, before the ordinary run of the 28th.
december = [r for r in whole if r.payment_date.month == 12]
print("December:", [f"{r.run.run_id}@{r.payment_date}" for r in december if r.run])
assert [r.payment_date.day for r in december] == [24, 28]

# December paid on 13 January 2027: the tax year 2027 pays the same
# quattordicesima as the competence year 2027 opened on 2026.
late = replace(plan, payment_dates={"2026-12-regular": date(2027, 1, 13)})
next_year = replace(
    plan, year=2027, current_year=CurrentYearTaxFacts.employment_only(2027, hired)
)
competence = engine.calculate_competence_year(
    replace(
        next_year,
        opening_state=engine.calculate_competence_year(late).next_opening_state,
    )
)
cash_2026 = engine.calculate_tax_year(TaxYearPlan(2026, (late,)))
cash = engine.calculate_tax_year(
    TaxYearPlan(
        2027,
        (late, next_year),
        opening_state=engine.close_tax_year(cash_2026.closing_state),
    )
)


def fourteenth(result: CompetenceYearResult | TaxYearResult) -> Decimal:
    """Find the quattordicesima of 2027.

    Returns:
        Its gross.
    """
    return next(
        r.period_gross
        for r in result.period_results
        if r.run is not None and r.run.run_id == "2027-06-fourteenth"
    )


assert fourteenth(cash) == fourteenth(competence)
print(f"Quattordicesima 2027: {fourteenth(cash)} on both plans")
