"""What the variable events and the amounts of a run are computed from.

Every run is March 2026.  Edilizia ANCE operai in Milano are paid the mensa
per day of presence: exempt up to 5.29 EUR a day at the site (TUIR art. 51
c. 2 lett. c), 105.80 for 20 days.  Igiene ambientale charges 10.00 a month
to its solidarity fund for a permanent worker.  ENPAIA stops the pension
contribution at 65.  Comparto Sanita pays 150 hours of study, prorated on a
fixed term (art. 62 c. 2).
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
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    FringeEvent,
    NightShiftEvent,
    ReinstatementBackpayEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.family.inputs import Dependent, DependentRelationship
from italian_payroll_engine.inputs import (
    ContributableHours,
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
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.period.step.input import services
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from tests.knowledge.italian_payroll_engine.sanita_cases import run as sanita_run

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.period.context.services import RunContext

_REPO = bundled_repository()


def _request(ccnl_id: str, level: str, **facts: object) -> PeriodCalculationRequest:
    facts.setdefault("employer", EmployerProfile(headcount=Headcount(50)))
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        opening_state=PeriodState.zero(),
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
    totals = replace(services.variable_events(ctx)[0], **event_totals)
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
    assert _amounts(ctx).fpls_days == Decimal(26)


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
    assert _amounts(ctx).solidarity_fixed == Decimal("10.00")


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
    assert _amounts(ctx).occupational_pension_fraction == Decimal(15) / Decimal(31)


def test_a_public_employee_carries_the_life_insurance_and_the_lost_pay() -> None:
    """The CCNL says no Assicurazione Sociale Vita: a no, not an unknown."""
    ctx = _context(
        "afam-aran",
        _REPO.load_ccnl("afam-aran").levels[0].code,
        sector=EmploymentSector.PUBLIC,
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    public = _amounts(ctx, tfr_only_lost=Decimal(25)).public
    assert public.life_insurance is False
    assert public.tfr_only_lost == Decimal(25)


@pytest.mark.parametrize(
    ("period", "run", "days"),
    [
        (EmploymentPeriod(date(2026, 1, 1)), None, 31),
        (EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 10)), None, 10),
        (EmploymentPeriod(date(2026, 1, 1)), PayrollRun.thirteenth(2026, 3), 0),
    ],
    ids=["whole-month", "left-on-the-10th", "extra-month"],
)
def test_the_deductions_are_on_the_employed_days_of_a_month(
    period: EmploymentPeriod, run: PayrollRun | None, days: int
) -> None:
    """Art. 23 c. 2 lett. a DPR 600/1973; an extra month takes none."""
    ctx = _commercio(employment_period=period, run=run)
    assert services._period_days(ctx) == days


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
    ("dependents", "within"),
    [
        ((_child(Decimal(0)),), True),
        ((_child(None),), None),
        ((_SPOUSE,), False),
    ],
    ids=["child-within", "income-unknown", "spouse-alone"],
)
def test_only_a_child_raises_the_fringe_threshold(
    dependents: tuple[Dependent, ...], within: bool | None
) -> None:
    """L. 207/2024 art. 1 c. 390: the children of art. 12 c. 2 TUIR."""
    ctx = _commercio(
        family_composition=FamilyComposition(dependents=dependents),
        events=(FringeEvent(date(2026, 3, 10), Decimal(100)),),
    )
    assert services._children_within_limit(ctx) is within


@pytest.mark.parametrize(
    ("family", "fact"),
    [(None, None), (FamilyComposition(dependents=(_child(None),)), "own_income")],
    ids=["no-composition", "child-of-unknown-income"],
)
def test_a_fringe_over_the_threshold_asks_for_the_income_of_a_known_child(
    family: FamilyComposition | None, fact: str | None
) -> None:
    """Without a composition no child's income is what is missing."""
    result = calculate_period(
        _request(
            "commercio-confcommercio",
            "4",
            family_composition=family,
            events=(FringeEvent(date(2026, 3, 10), Decimal(1500)),),
        ),
        repo=_REPO,
        resolver=bundled_policies(),
    )
    (issue,) = (i for i in result.issues if i.code == "fringe_threshold_undetermined")
    assert issue.fact == fact


@pytest.mark.parametrize(
    ("used", "on_the_night_work"),
    [(Decimal(0), Decimal("15.00")), (Decimal(1500), Decimal(0))],
    ids=["cap-free", "cap-used-up"],
)
def test_night_work_takes_the_substitute_tax_while_the_cap_lasts(
    used: Decimal, on_the_night_work: Decimal
) -> None:
    """L. 199/2025 art. 1 cc. 10-11: 15% on 100 EUR, up to 1,500 a year."""
    zero = PeriodState.zero()
    opening = replace(
        zero, cash=replace(zero.cash, work_time_regime=RegimeCapAccount(used))
    )

    def substitute_tax(*events: NightShiftEvent) -> Decimal:
        request = _request(
            "commercio-confcommercio",
            "4",
            sector=EmploymentSector.PRIVATE,
            employer=EmployerProfile(
                headcount=Headcount(50), activity=EmployerActivity.OTHER
            ),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(20_000)),
            events=events,
        )
        result = calculate_period(
            replace(request, opening_state=opening),
            repo=_REPO,
            resolver=bundled_policies(),
        )
        return sum(
            (
                e.amount
                for e in result.ledger_entries
                if e.account is AccountKind.SUBSTITUTE_TAX
            ),
            Decimal(0),
        )

    night = NightShiftEvent(date(2026, 3, 10), Decimal(100))
    assert substitute_tax(night) - substitute_tax() == on_the_night_work


def _study(hours: int) -> StudyPermitEvent:
    return StudyPermitEvent(
        date(2026, 3, 2),
        StudyPermitKind.RIGHT_TO_STUDY,
        Decimal(hours),
        Decimal(82),
    )


def test_a_fixed_term_study_bank_follows_its_own_term() -> None:
    """150 x 212 / 365 = 87.12 hours from January to July: 5 after 82 fit."""
    term = FixedTerm(term_ends_on=date(2026, 7, 31))
    sanita_run(3, _study(5), hired=date(2026, 1, 1), fixed_term=term)
    with pytest.raises(InvalidInputError, match="hours of right_to_study"):
        sanita_run(3, _study(6), hired=date(2026, 1, 1), fixed_term=term)


def test_a_permanent_study_bank_is_whole() -> None:
    """The 150 hours are not prorated: 6 after 82 fit."""
    result = sanita_run(3, _study(6), hired=date(2026, 1, 1))
    assert any(d.rule.endswith("right_to_study") for d in result.decisions)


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
