"""A payroll taken over from another provider on 31 March 2026.

Commercio level 4, hired on 1 January 2026.  The previous payroll paid
January to March and states the ratei it matured: one rateo of the June
quattordicesima, none paid.  The balances name them with
:class:`~italian_payroll_engine.inputs.ImportedRatei`; the imported state is stored as
JSON and read back unchanged, and the year resumed on it pays April
onwards, the quattordicesima with four ratei: the imported one and April to
June.
"""

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from italian_payroll_engine.inputs import (
    ContributionHistory,
    CurrentYearTaxFacts,
    EmployerActivity,
    EmploymentPeriod,
    EmploymentSector,
    ExtraMonthKind,
    FamilyComposition,
    ImportedRatei,
    InailCoverage,
    InpsBaseYtd,
    NoPensionFund,
    OpeningBalances,
    PaymentId,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
    stored_imported_state,
    stored_state_from_json,
    stored_state_to_json,
)

engine = PayrollEngine.bundled()
hired = date(2026, 1, 1)

# What the previous payroll paid and matured by 31 March.
balances = OpeningBalances(
    tax_year=2026,
    payments=tuple(
        PaymentId.parse(f"2026-0{m}-regular@2026-0{m}-28") for m in (1, 2, 3)
    ),
    inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
    recoveries=(),
    surtax_obligations=(),
    extra_month_windows=(
        ImportedRatei(
            kind=ExtraMonthKind.FOURTEENTH,
            payment_year=2026,
            through=date(2026, 3, 31),
            matured=Decimal(1),
        ),
    ),
)
state = engine.import_opening_balances(balances)

# The imported state survives storage.
text = stored_state_to_json(stored_imported_state(state))
read = stored_state_from_json(text).state
assert read == state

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
    opening_state=read,
)
result = engine.calculate_competence_year(plan)
runs = [r.run.run_id for r in result.period_results if r.run is not None]
assert runs[0] == "2026-04-regular"

fourteenth = next(
    r
    for r in result.period_results
    if r.run is not None and r.run.run_id == "2026-06-fourteenth"
)
print(f"Taken over: {len(runs)} runs from {runs[0]}")
print(f"Quattordicesima, 4 ratei of 12: {fourteenth.period_gross}")
