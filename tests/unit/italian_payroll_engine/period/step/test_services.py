"""The amounts and event stages preserve their own bases and postings."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    DecisionOrigin,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    HolidayWorkEvent,
    LeaveTakenEvent,
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.family.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    ContributionHistory,
    EmploymentPeriod,
    LeaveBalance,
    MothersExemption,
    NoPensionFund,
    PensionFundEnrolment,
    PublicEndOfService,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import ExtraMonthEarning
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import (
    run_amounts,
    run_decisions,
    run_events,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.family.models import FamilyDeductionRules
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.surtax.models import SurtaxRules


@pytest.fixture
def autoscuole() -> RunContext:
    """Use a UNASCA level 3 worker at half time.

    Returns:
        The June context without variable pay.
    """
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 6),
            payment_date=date(2026, 6, 26),
            ccnl_id="autoscuole-unasca",
            level_code="3",
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=PeriodState.zero(),
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ),
        bundled_repository(),
        bundled_policies(),
    )


def test_amounts_are_calculated_on_the_hourly_floor(autoscuole: RunContext) -> None:
    """INPS circ. 6/2026 §4: EUR 8.72 on 20 hours/week for 26/6 weeks."""
    run = run_amounts(autoscuole, variable_events(autoscuole)[0])
    floor = Decimal("8.72") * 20 * 26 / 6
    assert run.minimum_base is not None
    assert run.minimum_base.minimum == floor.quantize(Decimal("0.01"), ROUND_HALF_UP)
    expected_base = floor.quantize(Decimal(1), ROUND_HALF_UP)
    # The statutory worker IVS (9.19%) is charged on the rounded base.
    ivs = next(
        c for c in run.contribution_breakdown.components if c.name == "ivs_employee"
    )
    assert ivs.base == expected_base
    assert ivs.amount == (expected_base * Decimal("0.0919")).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )


@pytest.mark.parametrize(("actual", "base"), [(755, 756), (756, 756), (757, 757)])
def test_inps_base_does_not_reduce_pay_above_the_floor(
    autoscuole: RunContext, actual: int, base: int
) -> None:
    """The floor of EUR 755.73 is applied before rounding to the whole euro."""
    run = run_amounts(autoscuole, variable_events(autoscuole)[0])
    assert run.inps_base(Decimal(actual)) == Decimal(base)


def test_run_events_return_contractual_absence_in_each_base() -> None:
    """Two hours at EUR 10 reduce each base by EUR 20, as well as cash pay."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(20)),
        opening_state=PeriodState.zero(),
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(2), hourly_rate=Decimal(10)),),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    stage = run_events(ctx)
    assert (
        stage.totals.inps_base
        == stage.totals.irpef_base
        == stage.totals.tfr_base
        == -20
    )
    assert [item.amount for item in stage.items] == [Decimal(20)]
    assert [(entry.account, entry.amount) for entry in stage.entries] == [
        (AccountKind.EMPLOYEE_DEDUCTIONS, Decimal(20)),
    ]


def test_ivs_eligibility_follows_the_base_stages(autoscuole: RunContext) -> None:
    """The IVS eligibility decision sees the same rounded floor and follows IRPEF."""
    totals = variable_events(autoscuole)[0]
    decisions = run_decisions(autoscuole, totals, run_amounts(autoscuole, totals))
    assert tuple(decision.capability for decision in decisions[:6]) == (
        "base_salary",
        "inps_employee",
        "inps_employer",
        "tfr",
        "irpef",
        "ivs_ceiling_eligibility",
    )
    ceiling = decisions[5]
    # 2026 massimale (INPS circ. 6/2026); the base is EUR 8.72 x 20 x 26/6.
    assert ceiling.reason_code == "ceiling_not_reached"
    assert ceiling.amount is None
    assert ceiling.inputs["ceiling"] == Decimal(122295)
    assert ceiling.inputs["period_base"] == Decimal(756)
    assert all(d.capability != "assistance_contribution" for d in decisions)
    assert all(isinstance(d, CalculationDecision) for d in decisions)


def _context(request: PeriodCalculationRequest) -> RunContext:
    return build_context(request, bundled_repository(), bundled_policies())


def _domestic() -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(2026, 6),
        payment_date=date(2026, 6, 26),
        ccnl_id="lavoro-domestico-convivente",
        level_code="A",
        employer=EmployerProfile(headcount=Headcount(1)),
        weekly_hours=WeeklyHours(Decimal(30)),
        contributable_hours=ContributableHours(Decimal(120)),
    )


def test_minimum_is_refused_when_employee_contributions_exceed_pay(
    autoscuole: RunContext,
) -> None:
    """The EUR 756 rounded minimum would charge over EUR 69 on EUR 10 of pay."""
    totals = replace(
        variable_events(autoscuole)[0], inps_base=10 - autoscuole.monthly_gross
    )
    run = run_amounts(autoscuole, totals)
    assert run.minimum_base is not None
    assert run.minimum_base.reason is MinimumBaseReason.ABOVE_PAY
    assert run.minimum_base.minimum is None
    assert run.inps_base(Decimal(10)) == Decimal(10)
    ivs = next(
        c for c in run.contribution_breakdown.components if c.name == "ivs_employee"
    )
    assert ivs.base == Decimal(10)
    assert ivs.amount == Decimal("0.92")  # 10 x 9.19%, rounded to cents.


def test_public_ivs_keeps_cents_and_caps_contributions() -> None:
    """Public INPS keeps cents, and post-1995 enrolment caps the 2026 base.

    INPS circ. 6/2026 sets a EUR 122,295 ceiling.
    """
    day = date(2026, 11, 12)
    ctx = _context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 11),
            payment_date=date(2026, 11, 27),
            ccnl_id="funzioni-centrali-aran",
            level_code="FUNZIONARI",
            employer=EmployerProfile(headcount=Headcount(50)),
            public_end_of_service=PublicEndOfService.TFR_EMPLOYER,
            pension_fund=NoPensionFund(),
            contribution_history=ContributionHistory(date(2005, 3, 1)),
            opening_state=PeriodState(
                accrual=EmploymentAccrualState(
                    inps_bases=(InpsBaseYtd(2026, Decimal(121_500), Decimal(0)),),
                )
            ),
            events=(BonusEvent(day, Decimal("10.27")),),
        )
    )
    run = run_amounts(ctx, variable_events(ctx)[0])
    # FUNZIONARI pay of EUR 2227.99 plus the contributory bonus.
    actual = Decimal("2227.99") + Decimal("10.27")
    assert run.inps_base(actual) == actual
    assert run.ivs_ceiling is not None
    assert run.ivs_ceiling.period_base == actual
    ivs = next(
        c for c in run.contribution_breakdown.components if c.name == "ivs_employee"
    )
    assert ivs.base == Decimal(122_295 - 121_500)


@pytest.mark.parametrize(
    ("region", "town", "capability", "code"),
    [
        ("IT-25", None, "addizionale_regionale", "IT-25"),
        (None, "F205", "addizionale_comunale", "F205"),
    ],
)
def test_either_residence_code_selects_the_surtax_table(
    autoscuole: RunContext,
    region: str | None,
    town: str | None,
    capability: str,
    code: str,
) -> None:
    """Either jurisdiction alone defers its assessment to the conguaglio."""
    ctx = _context(replace(autoscuole.request, regione=region, comune_belfiore=town))
    run = run_amounts(ctx, variable_events(ctx)[0])
    (decision,) = [
        d for d in run.amounts.surtax.annual.decisions if d.capability == capability
    ]
    assert decision.reason_code == "determined_at_conguaglio"
    assert decision.inputs["code"] == code
    assert decision.inputs["tax_year"] == "2026"


class _NoResidenceOrFamilyTables(BundledKnowledgeRepository):
    """A repository with no access to the two optional tax tables."""

    def load_surtax_rules(self, year: int) -> SurtaxRules:
        """Reject attempts to access the optional surtax table.

        Raises:
            LookupError: The table is unavailable.
        """
        raise LookupError(year)

    def load_family_deduction_rules(self, year: int) -> FamilyDeductionRules:
        """Reject attempts to access the optional family table.

        Raises:
            LookupError: The table is unavailable.
        """
        raise LookupError(year)


def _spouse() -> FamilyComposition:
    return FamilyComposition((
        Dependent(
            DependentRelationship.SPOUSE,
            own_income=Decimal(0),
            residency_eligibility=True,
            dependent_from=None,
            dependent_until=None,
        ),
    ))


@pytest.mark.parametrize(
    "domestic", [False, True], ids=["no-declarations", "no-withholding"]
)
def test_optional_tax_tables_are_not_required_when_they_cannot_be_used(
    autoscuole: RunContext, *, domestic: bool
) -> None:
    """An absent declaration or a non-withholding employer needs no table access."""
    request = (
        replace(_domestic(), regione="IT-25", family_composition=_spouse())
        if domestic
        else autoscuole.request
    )
    ctx = build_context(request, _NoResidenceOrFamilyTables(), bundled_policies())
    run = run_amounts(ctx, variable_events(ctx)[0])
    assert run.amounts.surtax.annual.decisions == ()
    assert not [
        c for c in run.tax_computation.components if c.name == "family_deductions"
    ]


def test_declared_spouse_enters_the_tax_computation(autoscuole: RunContext) -> None:
    """Art. 12 TUIR: a dependent spouse gives EUR 690 in the EUR 35-40k band."""
    day = autoscuole.request.payment_date
    current = replace(
        CurrentYearTaxFacts.employment_only(2026, day), other_income=Decimal(35_000)
    )
    ctx = _context(
        replace(
            autoscuole.request,
            family_composition=_spouse(),
            current_year=current,
            planned_payments=(),
        )
    )
    run = run_amounts(ctx, variable_events(ctx)[0])
    (line,) = [
        c for c in run.tax_computation.components if c.name == "family_deductions"
    ]
    assert line.amount == Decimal(690)


def test_amounts_return_the_remaining_credit_recovery(autoscuole: RunContext) -> None:
    """June posts the second of eight EUR 15 installments of the current-year plan."""
    plan = RecoveryPlan("trattamento_integrativo", Decimal(120), Decimal(15), 8, 1)
    opening = PeriodState(
        cash=TaxCashState(
            tax_year=2026,
            obligations=EmploymentObligations(
                recoveries=(RecoveryObligation(2026, plan),)
            ),
        )
    )
    ctx = _context(replace(autoscuole.request, opening_state=opening))
    run = run_amounts(ctx, variable_events(ctx)[0])
    assert run.recovery_plan == replace(plan, installments_posted=2)


def test_amounts_apply_the_mothers_ivs_exemption(autoscuole: RunContext) -> None:
    """L. 213/2023: the EUR 69.48 worker IVS is below the EUR 250 monthly cap."""
    ctx = _context(
        replace(
            autoscuole.request, mothers_exemption=MothersExemption(date(2018, 1, 1))
        )
    )
    run = run_amounts(ctx, variable_events(ctx)[0])
    (cut,) = [
        c
        for c in run.contribution_breakdown.components
        if c.name == "mothers_ivs_exemption"
    ]
    assert cut.amount == Decimal("-69.48")  # EUR 756 x 9.19%, rounded to cents.


def test_social_cooperative_relief_is_recorded_on_the_actual_contributions(
    autoscuole: RunContext,
) -> None:
    """L. 381/1991 art. 4 c. 3 reduces both shares to zero and traces the relief."""
    ctx = _context(replace(autoscuole.request, type_b_disadvantaged=True))
    totals = variable_events(ctx)[0]
    run = run_amounts(ctx, totals)
    assert (
        run.contribution_breakdown.employee
        == run.contribution_breakdown.employer
        == Decimal(0)
    )
    (decision,) = [
        d
        for d in run_decisions(ctx, totals, run)
        if d.reason_code == "social_coop_relief_applied"
    ]
    # IVS alone on EUR 756 at 9.19% is EUR 69.48, before other employee shares.
    assert Decimal(str(decision.inputs["employee"])) >= Decimal("69.48")


class _UnversionedAgreement(BundledKnowledgeRepository):
    """Supply an agreement without an optional ruleset identity."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Leave the agreement version to the legal year fallback.

        Returns:
            The agreement with no optional ruleset identity.
        """
        return super().load_ccnl(ccnl_id).model_copy(update={"ruleset": None})


def test_domestic_assistance_decision_uses_hours_and_competence_year() -> None:
    """Art. 54 c. 2: EUR 0.06 an hour; without a ruleset use the competence year."""
    ctx = build_context(_domestic(), _UnversionedAgreement(), bundled_policies())
    totals = variable_events(ctx)[0]
    decisions = run_decisions(ctx, totals, run_amounts(ctx, totals))
    assert all(isinstance(d, CalculationDecision) for d in decisions)
    assert all(d.capability != "ivs_ceiling_eligibility" for d in decisions)
    (decision,) = [d for d in decisions if d.capability == "assistance_contribution"]
    assert decision.amount == 120 * Decimal("0.06")
    assert decision.rule_version == "2026"


@pytest.mark.parametrize(
    ("enrolment", "reason", "amount"),
    [
        (None, "required_fact_missing", None),
        (
            PensionFundEnrolment(
                fund_code="PRIAMO",
                employee_rate=Decimal("0.01"),
                tfr_to_fund=True,
                enrolled_on=date(2026, 5, 1),
            ),
            "enrolled",
            # Art. 35: on half the level 3 minimum plus contingenza (no EDR).
            (Decimal("987.04") + Decimal("439.83")) / 2,
        ),
    ],
)
def test_pension_decision_distinguishes_enrolled_from_unknown(
    autoscuole: RunContext,
    enrolment: PensionFundEnrolment | None,
    reason: str,
    amount: Decimal | None,
) -> None:
    """Unstated enrolment is unresolved, not a declaration of no fund."""
    ctx = build_context(
        replace(autoscuole.request, pension_fund=enrolment),
        _UnversionedAgreement(),
        bundled_policies(),
    )
    totals = variable_events(ctx)[0]
    (decision,) = [
        d
        for d in run_decisions(ctx, totals, run_amounts(ctx, totals))
        if d.capability == "pension_fund_contribution"
    ]
    assert decision.reason_code == reason
    assert decision.rule_version == "2026"
    if amount is None:
        assert decision.amount is None
    else:
        # The employer pays 1.5% plus the universal 1%; the worker pays 1%.
        assert decision.amount == sum(
            (amount * rate).quantize(Decimal("0.01"), ROUND_HALF_UP)
            for rate in (Decimal("0.015"), Decimal("0.01"), Decimal("0.01"))
        )


def test_renewal_decision_survives_the_amounts_stage(autoscuole: RunContext) -> None:
    """The events stage's renewal assessment is preserved, rather than recalculated."""
    renewal = CalculationDecision(
        capability="rinnovo_substitute_tax",
        status=CalculationStatus.FINAL,
        reason_code="substitute_tax_applied",
        rule="l-199-2025-art1-c7",
        rule_version="2026",
        amount=Decimal(5),  # A 5% levy on EUR 100 of eligible increments.
    )
    totals = replace(
        variable_events(autoscuole)[0], renewal=renewal, renewal_taxed=Decimal(100)
    )
    decisions = run_decisions(autoscuole, totals, run_amounts(autoscuole, totals))
    assert [d for d in decisions if d.capability == renewal.capability] == [renewal]


def test_level_overtime_prices_a_caller_supplied_hourly_rate(
    autoscuole: RunContext,
) -> None:
    """Commercio level 4: a weekday overtime hour at EUR 10 earns 15% extra."""
    event = OvertimeEvent(date(2026, 6, 10), Decimal(1), hourly_rate=Decimal(10))
    ctx = _context(
        replace(
            autoscuole.request,
            ccnl_id="commercio-confcommercio",
            level_code="4",
            weekly_hours=None,
            full_time_weekly_hours=None,
            events=(event,),
        )
    )
    totals = variable_events(ctx)[0]
    (decision,) = [
        d
        for d in run_decisions(ctx, totals, run_amounts(ctx, totals))
        if d.origin is DecisionOrigin.CALLER_SUPPLIED
    ]
    assert decision.amount == Decimal("11.50")


def test_a_caller_multiplier_uses_the_run_hourly_pay(autoscuole: RunContext) -> None:
    """ABI 3A1 earns EUR 2742.34 per month, with an hourly divisor of 204.92."""
    event = OvertimeEvent(date(2026, 6, 10), Decimal(2), multiplier=Decimal("1.25"))
    ctx = _context(
        replace(
            autoscuole.request,
            ccnl_id="bancari-abi",
            level_code="3A1",
            weekly_hours=None,
            full_time_weekly_hours=None,
            events=(event,),
        )
    )
    totals = variable_events(ctx)[0]
    (decision,) = [
        d
        for d in run_decisions(ctx, totals, run_amounts(ctx, totals))
        if d.origin is DecisionOrigin.CALLER_SUPPLIED
    ]
    assert decision.amount == (
        Decimal("2742.34") / Decimal("204.92") * 2 * Decimal("1.25")
    ).quantize(Decimal("0.01"), ROUND_HALF_UP)


@pytest.mark.parametrize(
    ("with_sickness", "error"),
    [(False, InvalidInputError), (True, OutOfScopeError)],
)
def test_excess_absences_are_classified_by_the_deduction_rules(
    autoscuole: RunContext, *, with_sickness: bool, error: type[Exception]
) -> None:
    """An excessive deduction cannot be allocated across two different quotas."""
    absence = AbsenceEvent(date(2026, 6, 10), Decimal(8), hourly_rate=Decimal(400))
    episode = SicknessEpisode("june", date(2026, 6, 3), date(2026, 6, 5))
    ctx = _context(
        replace(
            autoscuole.request,
            ccnl_id="commercio-confcommercio",
            level_code="4",
            weekly_hours=None,
            full_time_weekly_hours=None,
            events=(episode, absence) if with_sickness else (absence,),
        )
    )
    with pytest.raises(error) as caught:
        run_events(ctx)
    if with_sickness:
        assert isinstance(caught.value, OutOfScopeError)
        assert caught.value.reason == "sickness_with_unpaid_absence"
    else:
        assert isinstance(caught.value, InvalidInputError)
        assert caught.value.feature == "absence"


def test_carried_ex_holiday_uses_december_pay_at_the_february_deadline() -> None:
    """ABI art. 61(3): one 7.4h day valued at December pay times 13/360."""
    leave = LeaveAccount((
        LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal("88.8"), Decimal(0)),
    ))
    ctx = _context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 2),
            payment_date=date(2026, 2, 27),
            ccnl_id="bancari-abi",
            level_code="3A1",
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=PeriodState(
                accrual=EmploymentAccrualState(leave=leave),
                cash=TaxCashState(tax_year=2026),
            ),
            seniority=SeniorityFact(
                72, date(2026, 2, 1), SenioritySource.EMPLOYER_RECORDS
            ),
        )
    )
    expected = ((Decimal("2715.28") + 2 * Decimal("24.77")) * 13 / 360).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )
    assert [
        i.amount for i in run_events(ctx).items if i.item_id.startswith("leave_")
    ] == [expected]


def test_settlement_values_the_window_at_its_own_pay() -> None:
    """The Chimici D3 thirteenth includes the 3x7 shift average on the minimo."""
    payment = date(2026, 7, 27)
    ctx = _context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 7),
            payment_date=payment,
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="D3",
            employer=EmployerProfile(headcount=Headcount(50)),
            employment_period=EmploymentPeriod(date(2024, 1, 1), date(2026, 7, 31)),
            roles=frozenset({"turno_3x7"}),
            extra_month_settlements=(
                ExtraMonthAccrual(
                    kind=ExtraMonthKind.THIRTEENTH,
                    window=AccrualWindow(
                        date(2026, 1, 1), date(2026, 1, 1), date(2026, 12, 31)
                    ),
                    months=7,
                ),
            ),
        )
    )
    minimum = Decimal("2250.76")
    average = (minimum * Decimal("0.18")).quantize(Decimal("0.01"), ROUND_HALF_UP)
    (item,) = [i for i in run_events(ctx).items if isinstance(i, ExtraMonthEarning)]
    # The EUR 31 elemento perequativo enters the thirteenth but not the
    # base of the 18% average; each element is prorated and rounded on its own.
    assert item.amount == sum(
        (part * 7 / 12).quantize(Decimal("0.01"), ROUND_HALF_UP)
        for part in (minimum, Decimal(31), average)
    )


def test_event_stage_withholds_only_the_ferie_taken(autoscuole: RunContext) -> None:
    """UNASCA art. 23 D c. 5: take two days' share of the insurer's EUR 80."""
    leave = LeaveAccount(
        (LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(50), Decimal(0)),),
        insurer_ferie=Decimal(80),
    )
    ctx = _context(
        replace(
            autoscuole.request,
            opening_state=PeriodState(accrual=EmploymentAccrualState(leave=leave)),
            events=(LeaveTakenEvent(date(2026, 6, 10), LeaveBucket.FERIE, Decimal(2)),),
        )
    )
    stage = run_events(ctx)
    # 50 twelfths carried plus 22 twelfths accrued in June = six days.
    expected = (Decimal(80) * 2 / 6).quantize(Decimal("0.01"), ROUND_HALF_UP)
    assert [
        i.amount for i in stage.items if i.item_id.startswith("insurer_ferie_")
    ] == [expected]
    assert stage.totals.leave is not None
    assert stage.totals.leave.insurer_ferie == 80 - expected


def test_event_stage_withholds_the_insurer_share_of_an_extra_month_already_paid(
    autoscuole: RunContext,
) -> None:
    """UNASCA art. 23 D c. 5: June's regular run withholds June's share of the 14th."""
    # The injury on June 1 leaves three waiting days and 26 INAIL days.
    # At EUR 10/day for the two extra months, INAIL pays 26 x 10 x 60% = EUR 156.
    injury = WorkInjuryEvent(
        date(2026, 6, 1), date(2026, 6, 30), Decimal(10), Decimal(0)
    )
    opening = PeriodState(
        accrual=EmploymentAccrualState(
            competence_runs=(PayrollRun.fourteenth(2026, 6).identifier,),
        )
    )
    ctx = _context(
        replace(
            autoscuole.request,
            run=PayrollRun.regular(2026, 6),
            opening_state=opening,
            events=(injury,),
        )
    )
    assert [
        i.amount
        for i in run_events(ctx).items
        if i.item_id.startswith("insurer_ratei_")
    ] == [Decimal(78)]


def test_rest_day_places_caller_rated_night_overtime_after_worked_hours(
    autoscuole: RunContext,
) -> None:
    """ANEC night-holiday overtime beyond eight worked hours takes the 65% band."""
    day = date(2026, 6, 10)
    ctx = _context(
        replace(
            autoscuole.request,
            ccnl_id="esercizi-cinematografici-anec",
            level_code="3",
            weekly_hours=None,
            full_time_weekly_hours=None,
            weekly_rest_day=Weekday.WEDNESDAY,
            events=(
                HolidayWorkEvent(day, supplement_amount=Decimal(20), hours=Decimal(8)),
                OvertimeEvent(
                    day,
                    Decimal(1),
                    hourly_rate=Decimal(10),
                    kind=OvertimeKind.NIGHT_HOLIDAY,
                ),
            ),
        )
    )
    totals = variable_events(ctx)[0]
    decisions = run_decisions(ctx, totals, run_amounts(ctx, totals))
    (decision,) = [
        d
        for d in decisions
        if d.origin is DecisionOrigin.CALLER_SUPPLIED and d.capability == "overtime"
    ]
    assert decision.amount == Decimal("16.50")


def test_building_reduction_decision_reports_the_employer_cut(
    autoscuole: RunContext,
) -> None:
    """INPS circ. 131/2026: 11.50% off non-pension contributions excluding training."""
    ctx = _context(
        replace(
            autoscuole.request,
            period_id=PeriodId(2026, 5),
            payment_date=date(2026, 5, 27),
            ccnl_id="edilizia-ance",
            level_code="1",
            employer=EmployerProfile(headcount=Headcount(20), building_reduction=True),
            weekly_hours=WeeklyHours(Decimal(40)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ordinary_hours_worked=ContributableHours(Decimal(160)),
        )
    )
    totals = run_events(ctx).totals
    decisions = run_decisions(ctx, totals, run_amounts(ctx, totals))
    (decision,) = [
        d for d in decisions if d.reason_code == "building_reduction_applied"
    ]
    # The May base of EUR 1,870 x (34.28% - 23.81% - 0.30%) = EUR 190.18.
    assert decision.amount == (Decimal("190.18") * Decimal("0.115")).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )
    assert decision.rule_version == "2026"


def test_seniority_decision_reports_a_matured_increment(autoscuole: RunContext) -> None:
    """ABI art. 103 and annex 2: one EUR 49.54 increment after four years."""
    ctx = _context(
        replace(
            autoscuole.request,
            ccnl_id="bancari-abi",
            level_code="3A1",
            weekly_hours=None,
            full_time_weekly_hours=None,
            seniority=SeniorityFact(
                48, date(2026, 6, 1), SenioritySource.EMPLOYER_RECORDS
            ),
        )
    )
    totals = variable_events(ctx)[0]
    (decision,) = [
        d
        for d in run_decisions(ctx, totals, run_amounts(ctx, totals))
        if d.capability == "seniority"
    ]
    assert decision.amount == Decimal("49.54")


def test_contract_without_a_pension_fund_has_no_pension_decision(
    autoscuole: RunContext,
) -> None:
    """A declared non-member of a contract with no fund has nothing to trace."""
    ctx = _context(
        replace(
            autoscuole.request,
            ccnl_id="tessile-moda-artigianato-confartigianato",
            level_code="3",
            pension_fund=NoPensionFund(),
        )
    )
    totals = variable_events(ctx)[0]
    decisions = run_decisions(ctx, totals, run_amounts(ctx, totals))
    assert all(d.capability != "pension_fund_contribution" for d in decisions)
