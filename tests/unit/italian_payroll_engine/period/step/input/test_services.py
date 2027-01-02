"""What the variable events and the amounts of a run are computed from.

Every run is March 2026. The tests assemble dated pay, contribution and tax
inputs and post individual events, without calculating a payslip.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.proration.month.results import CountedHours
from italian_payroll_engine.compensation.proration.month.rules import worker_week
from italian_payroll_engine.compensation.renewal_minimum.rules import (
    RenewalMinimumAssessment,
)
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.events import (
    AbsenceEvent,
    FringeEvent,
    NightShiftEvent,
    ReinstatementBackpayEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.family.inputs import Dependent, DependentRelationship
from italian_payroll_engine.fund.health.services import FundOutcome
from italian_payroll_engine.inputs import (
    ContributableHours,
    CurrentYearTaxFacts,
    EmployerActivity,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    FixedTerm,
    PriorYearTaxFacts,
    PublicEndOfService,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.irpef.position.models import FiscalPosition
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
)
from italian_payroll_engine.period.step.input import services
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.tax_credit.foreign.inputs import ForeignTaxPaid
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.period.context.services import RunContext

_REPO = bundled_repository()


def _request(ccnl_id: str, level: str, **facts: object) -> PeriodCalculationRequest:
    facts.setdefault("employer", EmployerProfile(headcount=Headcount(50)))
    facts.setdefault("opening_state", PeriodState.zero())
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        **facts,  # type: ignore[arg-type]
    )


def _context(ccnl_id: str, level: str, **facts: object) -> RunContext:
    return build_context(_request(ccnl_id, level, **facts), _REPO, bundled_policies())


def _commercio(**facts: object) -> RunContext:
    return _context("commercio-confcommercio", "4", **facts)


def _amounts(ctx: RunContext, **event_totals: Any) -> _AmountsInput:  # noqa: ANN401
    """Return the amounts input of ``ctx``, its event totals changed.

    Returns:
        The input.
    """
    totals = replace(_EventTotals(*(Decimal(0),) * 7), **event_totals)
    return services.amounts_input(ctx, totals, None, None, ivs_ceiling_applies=False)


def test_the_substitute_pay_adds_the_three_regimes() -> None:
    """100 of renewal, 30 of night work and 7 of nurse overtime."""
    inp = _amounts(
        _commercio(),
        renewal_taxed=Decimal(100),
        work_time_cap_used=Decimal(30),
        nurse_overtime_taxed=Decimal(7),
    )
    assert inp.substitute_pay == Decimal(137)


def test_the_figurative_pay_of_the_events_is_carried() -> None:
    """Pay credited but not paid stays apart from the bases."""
    inp = _amounts(_commercio(), figurative_pay=Decimal(40))
    assert inp.event_figurative_pay == Decimal(40)


def test_the_exempt_site_meal_leaves_both_bases() -> None:
    """20 days x 5.29 = 105.80 off the INPS and the IRPEF bases."""
    ctx = _context(
        "edilizia-ance",
        "3",
        category=WorkerCategory.OPERAIO,
        work_province="IT-MI",
        presence_days=20,
        ordinary_hours_worked=ContributableHours(Decimal(160)),
    )
    inp = _amounts(ctx, inps_base=Decimal(200), irpef_base=Decimal(300))
    assert (inp.event_inps_base, inp.event_irpef_base) == (
        Decimal("94.20"),
        Decimal("194.20"),
    )


def test_a_home_worker_of_the_old_cohort_brings_the_ern_bases() -> None:
    """2% of an ERN tariff of 800 is 16, beside the employer rate of 1.74%."""
    ctx = _context(
        "tessile-smi",
        "3",
        roles=frozenset({
            "lavorante_a_domicilio",
            "home_worker_pre_1993_public_insurance",
        }),
        pension_fund=PensionFundEnrolment("PREVIMODA", Decimal("0.015"), True),
        home_work=HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(800)),
    )
    inp = _amounts(ctx)
    assert (
        inp.home_pension_ern_base,
        inp.home_pension_tfr_amount,
        inp.home_pension_employer_rate,
    ) == (Decimal(800), Decimal(16), Decimal("0.0174"))


def test_a_home_worker_outside_the_cohort_has_no_ern_bases() -> None:
    """Enrolled without the role: the ordinary contributions alone."""
    ctx = _context(
        "tessile-smi",
        "3",
        roles=frozenset({"lavorante_a_domicilio"}),
        pension_fund=PensionFundEnrolment("PREVIMODA", Decimal("0.015"), True),
        home_work=HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(800)),
    )
    assert services._home_pension_bases(ctx) == (None, None, None)


def test_a_fixed_term_of_the_cinemas_counts_its_fpls_days() -> None:
    """A whole month of 26 days."""
    ctx = _context(
        "esercizi-cinematografici-anec",
        _REPO.load_ccnl("esercizi-cinematografici-anec").levels[2].code,
        contract_type=FixedTerm(term_ends_on=date(2026, 7, 31)),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    inp = _amounts(ctx)
    assert inp.fpls_days == Decimal(26)
    assert inp.fixed_term_in_year is True


def test_the_recoveries_of_the_tax_year_are_taken_up() -> None:
    """One plan for each credit, neither taken for the other."""
    trattamento = RecoveryPlan(
        "trattamento_integrativo", Decimal(80), Decimal(10), 8, 1
    )
    ulteriore = RecoveryPlan(
        "ulteriore_detrazione_lavoro", Decimal(90), Decimal(9), 10, 2
    )
    ctx = _commercio()
    cash = replace(
        ctx.request.opening_state.cash,
        obligations=EmploymentObligations(
            recoveries=(
                RecoveryObligation(2026, trattamento),
                RecoveryObligation(2026, ulteriore),
            )
        ),
    )
    opening = replace(ctx.request.opening_state, cash=cash)
    inp = _amounts(replace(ctx, request=replace(ctx.request, opening_state=opening)))
    assert (inp.recovery_plan, inp.ulteriore_plan) == (trattamento, ulteriore)


def test_a_permanent_worker_owes_the_fixed_solidarity_amount() -> None:
    """10.00 a month, whatever the pay."""
    ctx = _context(
        "igiene-ambientale-utilitalia",
        "D1",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    inp = _amounts(ctx)
    assert inp.solidarity_fund is not None
    assert inp.solidarity_fixed == Decimal("10.00")
    # Art. 65 cc. 11 and 13: 10 contractual plus 5 insurance without enrolment.
    assert inp.contractual_fund.amount == Decimal(15)


def test_the_pension_contribution_stops_at_the_birthday() -> None:
    """65 on 16 March 2026: 15 of the 31 days."""
    ccnl = _REPO.load_ccnl("impiegati-tecnici-agricoli")
    ctx = _context(
        ccnl.meta.ccnl_id,
        ccnl.levels[1].code,
        category=WorkerCategory.IMPIEGATO,
        seniority=SeniorityFact(
            months=60,
            source=SenioritySource.EMPLOYER_RECORDS,
            as_of=date(2026, 3, 1),
            birth_date=date(1961, 3, 16),
        ),
    )
    inp = _amounts(ctx)
    assert inp.occupational_fund is not None
    assert inp.occupational_pension_fraction == Decimal(15) / Decimal(31)


@pytest.mark.parametrize("stated", [None, True], ids=["contract-default", "override"])
def test_a_public_employee_carries_the_life_insurance_and_the_lost_pay(
    stated: bool | None,
) -> None:
    """The AFAM default is no ASV; a stated yes takes precedence."""
    ctx = _context(
        "afam-aran",
        _REPO.load_ccnl("afam-aran").levels[0].code,
        sector=EmploymentSector.PUBLIC,
        public_end_of_service=PublicEndOfService.TFR_INPS,
        employer=EmployerProfile(headcount=Headcount(50), public_life_insurance=stated),
    )
    public = _amounts(ctx, tfr_only_lost=Decimal(25)).public
    assert public.life_insurance is (stated is True)
    assert public.end_of_service is PublicEndOfService.TFR_INPS
    assert public.tfr_only_lost == Decimal(25)
    assert public.tfr_only_pay == Decimal(0)
    assert public.uplift_excluded == Decimal(0)


@pytest.mark.parametrize(
    ("period", "run", "unpaid", "days"),
    [
        (EmploymentPeriod(date(2026, 1, 1)), None, None, 31),
        (EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 10)), None, None, 10),
        (EmploymentPeriod(date(2026, 1, 1)), PayrollRun.thirteenth(2026, 3), None, 0),
        (EmploymentPeriod(date(2026, 1, 1)), None, 1, 30),
        (EmploymentPeriod(date(2026, 1, 1)), None, 31, 0),
    ],
    ids=["whole-month", "left-on-the-10th", "extra-month", "one-unpaid", "all-unpaid"],
)
def test_the_deductions_are_on_the_employed_days_of_a_month(
    period: EmploymentPeriod, run: PayrollRun | None, unpaid: int | None, days: int
) -> None:
    """Art. 23 c. 2 lett. a DPR 600/1973: days employed and paid; extra months none."""
    events = (
        ()
        if unpaid is None
        else (
            AbsenceEvent(
                date(2026, 3, 1),
                Decimal(8),
                end_date=date(2026, 3, unpaid),
                no_pay_due=True,
            ),
        )
    )
    ctx = _commercio(employment_period=period, run=run, events=events)
    assert _amounts(ctx).period_days == days


def _child(income: Decimal | None) -> Dependent:
    return Dependent(
        DependentRelationship.CHILD,
        birth_date=date(2015, 1, 1),
        own_income=income,
        dependent_from=None,
        dependent_until=None,
    )


_SPOUSE = Dependent(
    DependentRelationship.SPOUSE,
    own_income=Decimal(0),
    dependent_from=None,
    dependent_until=None,
)


@pytest.mark.parametrize(
    ("family", "taxable", "missing"),
    [
        (FamilyComposition(dependents=(_child(Decimal(0)),)), 0, ()),
        (FamilyComposition(dependents=(_child(None),)), 1500, ("own_income",)),
        (FamilyComposition(dependents=(_SPOUSE,)), 1500, ()),
        (None, 1500, (None,)),
    ],
    ids=["child-within", "income-unknown", "spouse-alone", "no-composition"],
)
def test_only_a_child_raises_the_fringe_threshold(
    family: FamilyComposition | None, taxable: int, missing: tuple[str | None, ...]
) -> None:
    """L. 207/2024 art. 1 c. 390: a child of art. 12 c. 2 TUIR lifts 1,000 to 2,000."""
    ctx = _commercio(
        family_composition=family,
        events=(FringeEvent(date(2026, 3, 10), Decimal(1500)),),
    )
    totals, items, _ = services.variable_events(ctx)
    assert items[0].item_id.startswith(f"{ctx.run_id}_evt")
    assert totals.irpef_base == Decimal(taxable)
    assert (
        tuple(
            i.fact for i in totals.issues if i.code == "fringe_threshold_undetermined"
        )
        == missing
    )


def test_a_part_time_reinstatement_restores_its_share_of_the_minimum() -> None:
    """Half a week restores half of what a full week does."""
    events = (
        ReinstatementBackpayEvent(
            event_date=date(2026, 3, 10),
            first_day=date(2026, 1, 1),
            last_day=date(2026, 1, 31),
            already_paid=Decimal(0),
            separate_tax_rate=Decimal("0.23"),
        ),
    )

    def restored(hours: int) -> Decimal:
        ctx = _context(
            "universita-aran",
            "COLLABORATORE",
            sector=EmploymentSector.PUBLIC,
            weekly_hours=WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(36)),
            events=events,
        )
        (item,) = services.variable_events(ctx)[1]
        return item.amount

    assert restored(36) > 0
    assert abs(restored(18) * 2 - restored(36)) <= Decimal("0.01")


def test_sick_days_the_payslip_pays_count_as_paid_for_the_fund() -> None:
    """500 off for sickness and 500 of it paid: the fund takes the whole month."""
    ctx = _context(
        "tessile-smi",
        "3",
        pension_fund=PensionFundEnrolment("PREVIMODA", Decimal("0.015"), True),
    )
    whole = _amounts(ctx).pension
    assert whole is not None
    sick = _amounts(ctx, irpef_base=Decimal(-500), paid_sick_gap=Decimal(500))
    assert sick.pension == whole


@pytest.mark.parametrize(
    ("total", "base"),
    [
        ("tfr_base", "event_tfr_base"),
        ("separate_irpef_base", "event_separate_base"),
        ("apart_inps_base", "event_apart_inps_base"),
        ("substitute_base", "event_substitute_base"),
    ],
)
def test_each_event_base_keeps_its_own_amount(total: str, base: str) -> None:
    """An event amount in one category goes to the matching amounts input."""
    assert getattr(_amounts(_commercio(), **{total: Decimal(24)}), base) == Decimal(24)


@pytest.mark.parametrize(
    ("field", "expected"),
    [
        ("monthly_gross", Decimal("1257.46") + Decimal("524.22")),
        ("category", WorkerCategory.IMPIEGATO),
        ("weekly_hours", Decimal(40)),
        ("run_month", 3),
        ("run_kind", RunKind.REGULAR),
        ("tfr_treasury_fund", True),
        ("withholding_agent", True),
        ("fixed_term_in_year", False),
        ("conguaglio", False),
        ("surtax_obligations", ()),
        ("foreign_taxes", ()),
        ("deferred_irpef", Decimal(0)),
    ],
)
def test_regular_amounts_keep_pay_facts_and_defaults(
    field: str, expected: object
) -> None:
    """March level 4: 1,257.46 minimum plus 524.22 contingency, no settlement."""
    ctx = _commercio(
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(40)),
        tfr_treasury_fund=True,
    )
    assert getattr(_amounts(ctx), field) == expected


def test_amounts_carry_the_run_contexts_pay_and_tax_terms() -> None:
    """Amounts read the opening cash, projected pay and rules of this run."""
    ctx = _commercio()
    inp = _amounts(ctx)
    assert inp.opening == ctx.opening.cash
    assert inp.upcoming_gross == ctx.upcoming_gross
    assert inp.withholding == ctx.withholding
    assert inp.rules is ctx.contract.year_rules
    assert inp.pdr_rules is ctx.var_pay_rules.pdr
    assert inp.contract_type == ctx.request.contract_type


def test_fiscal_position_keeps_the_declared_residence_family_and_income() -> None:
    """Amounts need both levels of residence as well as family and income."""
    family = FamilyComposition(dependents=(_SPOUSE,))
    facts = CurrentYearTaxFacts.employment_only(2026, date(2026, 3, 1))
    ctx = _commercio(
        regione="IT-25",
        comune_belfiore="F205",
        family_composition=family,
        current_year=facts,
    )
    inp = _amounts(ctx)
    assert inp.position == FiscalPosition("IT-25", "F205", family, facts)


@pytest.mark.parametrize(("used", "taxed"), [(1490, 10), (1500, 0)])
def test_night_pay_uses_only_the_remaining_annual_substitute_room(
    used: int,
    taxed: int,
) -> None:
    """L. 199/2025 cc. 10-11: 100 EUR of night pay against the 1,500 EUR cap."""
    zero = PeriodState.zero()
    opening = replace(
        zero, cash=replace(zero.cash, work_time_regime=RegimeCapAccount(Decimal(used)))
    )
    ctx = _commercio(
        sector=EmploymentSector.PRIVATE,
        employer=EmployerProfile(
            headcount=Headcount(50), activity=EmployerActivity.OTHER
        ),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(20000)),
        opening_state=opening,
        events=(NightShiftEvent(date(2026, 3, 10), Decimal(100)),),
    )
    totals, _, _ = services.variable_events(ctx)
    assert totals.work_time_cap_used == Decimal(taxed)
    assert totals.irpef_base == Decimal(100 - taxed)


@pytest.mark.parametrize(
    ("fixed_term", "hire", "weekly", "taken", "expected"),
    [
        (False, date(2026, 1, 1), 36, 82, Decimal(150)),
        (False, date(2026, 1, 1), 20, 60, Decimal(75)),
        (True, date(2026, 1, 1), 36, 82, InvalidInputError),
        (True, None, 36, 0, MissingRequiredFactError),
    ],
    ids=["permanent", "half-time", "short-bank", "undated-hire"],
)
def test_the_study_bank_uses_the_working_week_and_the_agreed_term(
    fixed_term: bool,
    hire: date | None,
    weekly: int,
    taken: int,
    expected: Decimal | type[InvalidInputError | MissingRequiredFactError],
) -> None:
    """Sanità prorates by term; Commercio grants half the bank at half time."""
    half_time = weekly == 20
    ctx = _context(
        "commercio-confcommercio" if half_time else "sanita-aran",
        "4" if half_time else "PROFESSIONISTI",
        sector=EmploymentSector.PRIVATE if half_time else EmploymentSector.PUBLIC,
        employment_period=None if hire is None else EmploymentPeriod(hire),
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(40 if half_time else 36)),
        **(
            {"contract_type": FixedTerm(term_ends_on=date(2026, 7, 31))}
            if fixed_term
            else {}
        ),
        events=(
            StudyPermitEvent(
                date(2026, 3, 2),
                StudyPermitKind.RIGHT_TO_STUDY,
                Decimal(6),
                Decimal(taken),
            ),
        ),
    )
    if isinstance(expected, type):
        with pytest.raises(expected) as raised:
            services.variable_events(ctx)
        if isinstance(raised.value, InvalidInputError):
            assert raised.value.field == "StudyPermitEvent.hours"
        else:
            assert raised.value.feature == "leave"
    else:
        totals, _, _ = services.variable_events(ctx)
        (decision,) = (d for d in totals.decisions if d.rule.endswith("right_to_study"))
        assert decision.inputs["hours_granted"] == expected


@pytest.mark.parametrize(
    ("ccnl", "variant", "expected"),
    [
        ("commercio-confcommercio", "no-work-rules", None),
        ("commercio-confcommercio", "no-sickness-rules", None),
        ("commercio-confcommercio", "bundled", None),
        ("esercizi-cinematografici-anec", "bundled", None),
        ("pubblici-esercizi-fipe-angem", "bundled", "pubblici_esercizi"),
        ("pubblici-esercizi-fipe-angem", "unmapped", "unmapped"),
    ],
)
def test_only_a_sick_pay_regime_with_an_additional_contribution_is_carried(
    ccnl: str,
    variant: str,
    expected: str | None,
) -> None:
    """A named INPS regime survives unless its rate row waives the contribution."""
    ctx = _context(ccnl, _REPO.load_ccnl(ccnl).levels[0].code)
    agreement = ctx.contract.ccnl
    work = agreement.work_rules
    assert work is not None
    if variant == "no-work-rules":
        work = None
    elif variant == "no-sickness-rules":
        work = work.model_copy(update={"sickness_rules": None})
    elif variant == "unmapped":
        sickness = work.sickness_rules
        assert sickness is not None
        work = work.model_copy(
            update={
                "sickness_rules": sickness.model_copy(
                    update={"inps_regime": "unmapped"}
                )
            }
        )
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=agreement.model_copy(update={"work_rules": work})
        ),
    )
    assert _amounts(ctx).sick_pay_regime == expected


def test_a_live_in_domestic_worker_bands_on_cash_board_and_the_thirteenth() -> None:
    """Tables A and F: (908.10 + 199.80) x 13 / (54 x 52) = 5.13."""
    ctx = _context(
        "lavoro-domestico-convivente",
        "A",
        weekly_hours=WeeklyHours(Decimal(54)),
        contributable_hours=ContributableHours(Decimal(200)),
    )
    inp = _amounts(ctx)
    assert inp.in_kind == Decimal("199.80")
    assert inp.domestic_hourly_rate == Decimal("5.13")
    assert inp.contributable_hours == Decimal(200)
    assert inp.withholding_agent is False


def test_domestic_assistance_supplies_both_contractual_hourly_rates() -> None:
    """Cas.Sa.Colf art. 54 c. 2: 6 cents per hour, of which 2 are the worker's."""
    ctx = _context(
        "lavoro-domestico-convivente", "A", weekly_hours=WeeklyHours(Decimal(54))
    )
    assistance = _amounts(ctx).assistance
    assert assistance is not None
    assert (assistance.employee_per_hour, assistance.employer_per_hour) == (
        Decimal("0.02"),
        Decimal("0.04"),
    )


def test_poste_keeps_the_special_fund_and_its_uplift_exclusion() -> None:
    """Ex IPOST replaces ordinary IVS; the EUR 517.03 contingency is not uplifted."""
    public = _amounts(_context("poste-italiane-k700", "F")).public
    assert public.special_fund is not None
    assert public.special_fund.code == "FONDO_QUIESCENZA_EX_IPOST"
    assert public.uplift_excluded == Decimal("517.03")


def test_a_primary_teacher_keeps_the_tfr_only_pay_and_enam_stipendio() -> None:
    """RPD of 205.10 is TFR-only; ENAM takes stipendio without the 532.01 IIS."""
    hired = date(2025, 1, 1)
    ctx = _context(
        "istruzione-ricerca-aran",
        "DOCENTE_INFANZIA_PRIMARIA",
        sector=EmploymentSector.PUBLIC,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    public = _amounts(ctx).public
    assert public.tfr_only_pay == Decimal("205.10")
    assert public.enam_stipendio == Decimal("1945.26") - Decimal("532.01")
    assert public.regime_notice is not None
    assert public.regime_notice.code == "public_end_of_service_assumed"


def test_amounts_keep_the_supplied_tax_and_contribution_rules() -> None:
    """The caller's minimum and ceiling decision accompany the tax tables."""
    impatriati = ImpatriatiRegime(date(2025, 1, 1))
    ctx = _commercio(impatriati=impatriati, regione="IT-25", comune_belfiore="F205")
    surtax = _REPO.load_surtax_rules(2026)
    family = _REPO.load_family_deduction_rules(2026)
    inp = services.amounts_input(
        ctx,
        _EventTotals(*(Decimal(0),) * 7),
        surtax,
        family,
        ivs_ceiling_applies=True,
        inps_minimum=Decimal(1200),
    )
    assert inp.surtax_rules is surtax
    assert inp.family_deduction_rules is family
    assert inp.impatriati == impatriati
    assert inp.ivs_ceiling_applies is True
    assert inp.inps_minimum == Decimal(1200)


@pytest.mark.parametrize(
    "settled", [False, True], ids=["first-settlement", "resettled"]
)
def test_conguaglio_takes_a_prior_employers_withholding_only_once(
    settled: bool,
) -> None:
    """The earlier 31 days always join the current 31; 230 withheld joins once."""
    first, last = date(2026, 3, 1), date(2026, 3, 31)
    prior = PriorEmployerIncome(
        EmploymentSpell(date(2026, 1, 1), date(2026, 1, 31), False),
        Decimal(1000),
        Decimal(230),
        *(Decimal(0),) * 5,
    )
    facts = replace(
        CurrentYearTaxFacts.employment_only(2026, first),
        other_employment_income=Decimal(1000),
        prior_employers=(prior,),
    )
    run = PayrollRun(RunKind.TERMINATION, 3, 2026)
    zero = PeriodState.zero()
    earlier = PaymentId(PayrollRun.regular(2026, 3).identifier, date(2026, 3, 26))
    opening = replace(
        zero,
        accrual=replace(
            zero.accrual, competence_runs=(earlier.run_id,) if settled else ()
        ),
        cash=replace(
            zero.cash,
            tax_year=2026,
            payments=(earlier,) if settled else (),
            conguaglio=earlier if settled else None,
        ),
    )
    ctx = _commercio(
        employment_period=EmploymentPeriod(first, last),
        run=run,
        current_year=facts,
        opening_state=opening,
    )
    inp = _amounts(ctx)
    assert inp.run_kind is RunKind.TERMINATION
    assert inp.installment_run.final
    assert inp.conguaglio is True
    assert inp.prior.irpef_withheld == Decimal(0 if settled else 230)
    assert inp.eligible_work_days == 62


def test_open_obligations_and_foreign_tax_are_carried_to_amounts() -> None:
    """Use only this tax year's deferred IRPEF, but keep the earlier surtax plan."""
    surtax = SurtaxObligation.open(
        SurtaxComponent.REGIONAL_BALANCE, 2025, "IT-25", Decimal(90)
    )
    current = DeferredShortfall(2026, date(2026, 2, 27), date(2026, 2, 1), Decimal(25))
    earlier = DeferredShortfall(
        2025, date(2025, 12, 27), date(2025, 12, 1), Decimal(40)
    )
    obligations = EmploymentObligations(
        surtax=(surtax,), deferred_shortfall=(earlier, current)
    )
    zero = PeriodState.zero()
    opening = replace(zero, cash=replace(zero.cash, obligations=obligations))
    taxes = (ForeignTaxPaid("FR", Decimal(500), Decimal(40)),)
    inp = _amounts(
        _commercio(
            opening_state=opening, prior_year=PriorYearTaxFacts(foreign_taxes=taxes)
        )
    )
    assert inp.surtax_obligations == (surtax,)
    assert inp.deferred_irpef == Decimal(25)
    assert inp.foreign_taxes == taxes


def test_opening_contribution_figures_of_the_competence_year_are_carried() -> None:
    """Current-year INPS base and IVS already withheld both include other employers."""
    base = InpsBaseYtd(
        2026, Decimal(4000), Decimal(1000), Decimal(7), Decimal(3), 2, Decimal(2000)
    )
    zero = PeriodState.zero()
    opening = replace(zero, accrual=replace(zero.accrual, inps_bases=(base,)))
    inp = _amounts(_commercio(opening_state=opening))
    assert inp.ytd_inps_base == Decimal(5000)
    assert inp.additional_ivs.withheld == Decimal(10)
    assert inp.additional_ivs.month_base == Decimal(0)


def test_upcoming_pay_projects_both_fund_elements_and_taxed_renewal() -> None:
    """Two upcoming full months at 100, with 10 in elements and 8 taxed apart each."""
    ctx = _commercio()
    regular = MonthlyPayChain(Decimal(100), Decimal(0), ())
    decision = CalculationDecision(
        "rinnovo_substitute_tax",
        CalculationStatus.FINAL,
        "requirements_met",
        "rinnovo",
        "2026",
        amount=Decimal("0.40"),
    )
    inp = _amounts(
        replace(
            ctx,
            regular_chain=regular,
            chain=regular,
            upcoming_gross=Decimal(200),
            funds=FundOutcome(elements=Decimal(10)),
            renewal=RenewalMinimumAssessment(decision, (), Decimal(8)),
        )
    )
    assert inp.upcoming_elements == Decimal(20)
    assert inp.upcoming_substitute == Decimal(16)


def test_tfr_restores_the_unpaid_hours_on_the_regular_chain() -> None:
    """Eight kept hours of a 1,600 / 160 monthly chain restore 80 in the TFR base."""
    ctx = _commercio()
    regular = MonthlyPayChain(Decimal(1600), Decimal(0), ())
    hourly = CountedHours(
        Decimal(152),
        Decimal(160),
        Decimal(0),
        week=worker_week(None, Decimal(40), None, 5),
        kept=Decimal(8),
    )
    inp = _amounts(
        replace(
            ctx,
            regular_chain=regular,
            chain=regular.scaled(Decimal("0.95")),
            proration=replace(ctx.proration, hourly=hourly),
        )
    )
    assert inp.tfr_excluded == Decimal(-80)
    assert inp.tfr_pay == Decimal(1600)


def test_tfr_carries_the_quota_for_pay_lost_to_solidarity() -> None:
    """Art. 2120 c. 3 c.c.: 135 in protected lost wages accrues 135 / 13.5."""
    assert _amounts(
        _commercio(solidarity_lost_tfr_pay=Decimal(135))
    ).extra_tfr_quota == Decimal(10)
