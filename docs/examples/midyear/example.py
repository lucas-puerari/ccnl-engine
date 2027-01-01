"""A payroll started in June 2026 on a state built by hand.

Commercio level 4, hired on 1 January 2026.  January to May were paid
elsewhere: their totals go into a
:class:`~italian_payroll_engine.inputs.PeriodState`, and June is computed
on it.  The totals are those the engine computes for these months of the same
worker, so June comes out as in the yearly plan.
"""

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import (
    ContributionHistory,
    CurrentYearTaxFacts,
    EarningsYtd,
    EmployerActivity,
    EmploymentAccrualState,
    EmploymentPeriod,
    EmploymentSector,
    EmploymentSpell,
    ExtraMonthKind,
    ExtraMonthWindow,
    FamilyComposition,
    InailCoverage,
    InpsBaseYtd,
    LeaveAccount,
    LeaveBalance,
    NoPensionFund,
    PaymentId,
    PeriodState,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    TaxCashState,
    TaxYtd,
    TfrQuotaYtd,
    UlterioreDetrazioneAccount,
    WorkerCategory,
)

hired = date(2026, 1, 1)
paid = tuple(PaymentId.parse(f"2026-0{m}-regular@2026-0{m}-28") for m in range(1, 6))

# What is accrued, by competence: closed runs, INPS base, TFR, leave, ratei.
accrual = EmploymentAccrualState(
    competence_runs=tuple(payment.run_id for payment in paid),
    inps_bases=(InpsBaseYtd(2026, Decimal(8920), Decimal(0)),),
    tfr_quotas=(TfrQuotaYtd(2026, Decimal("616.05")),),
    # Leave accrued and taken, in twelfths of a day or hour: 130 is 10.83.
    leave=LeaveAccount(
        balances=(
            LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(130), Decimal(0)),
            LeaveBalance(LeaveBucket.ROL, 2026, Decimal(0), Decimal(0)),
            LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, Decimal(160), Decimal(0)),
        )
    ),
    extra_month_windows=tuple(
        ExtraMonthWindow(kind, 2026, date(2026, 5, 31), matured=Decimal(5))
        for kind in (ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH)
    ),
)
# What is paid, by cash: payments and totals of the tax year.
cash = TaxCashState(
    tax_year=2026,
    payments=paid,
    earnings=EarningsYtd(
        gross=Decimal("8918.75"),
        taxable=Decimal("8038.45"),
        inps_employee=Decimal("870.30"),
    ),
    tax=TaxYtd(irpef=Decimal("407.40")),
    ulteriore_detrazione=UlterioreDetrazioneAccount(
        recognized=Decimal("413.69"), due=Decimal(1000)
    ),
    employment_spells=(EmploymentSpell(hired, date(2026, 12, 31), fixed_term=False),),
)
opening = PeriodState(accrual=accrual, cash=cash)

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=6),
        payment_date=date(2026, 6, 28),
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
            # Permits left at year end are paid then, not carried over.
            permit_carryover=False,
        ),
        facts=PeriodFacts(
            regione="IT-88",
            comune_belfiore="A192",
            family_composition=FamilyComposition(),
        ),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(40_000)),
        current_year=CurrentYearTaxFacts.employment_only(2026, hired),
        opening_state=opening,
    )
)
print(f"June gross: {result.period_gross}")
print(f"June net: {result.period_net}")
print(f"Blockers: {[i.code for i in result.issues if i.blocks]}")
