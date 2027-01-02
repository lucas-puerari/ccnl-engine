"""The notice terms read from the run: pay, contract, clauses and training.

A Turismo level 4 run of November 2026 (14 payments a year), with the CCNL,
the request or a pay rule changed one at a time.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.lodging.inputs import (
    LodgingHeating,
    ServiceLodging,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NoPensionFund,
    Permanent,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice import services
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.fixed_term.models import (
    FixedTermResignation,
)
from italian_payroll_engine.termination.notice.services import (
    NoticeTerms,
    notice_terms,
)
from italian_payroll_engine.termination.notice.training.models import (
    TrainingExtension,
)
from italian_payroll_engine.termination.notice.types import NoticeAbsence
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.shift_average.models import ShiftAverage
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D = TerminationCause.DISMISSAL
_R = TerminationCause.RESIGNATION
_HIRED = date(2026, 1, 1)
_ENDED = date(2026, 11, 30)


def _context(
    ccnl_id: str = "turismo-federalberghi", *, level: str = "4", **changes: object
) -> RunContext:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=11),
        payment_date=date(2026, 11, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(10)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=11, year=2026),
        employment_period=EmploymentPeriod(_HIRED, None),
    )
    return build_context(
        replace(request, **changes),  # type: ignore[arg-type]
        bundled_repository(),
        bundled_policies(),
    )


def _requested(ctx: RunContext, **changes: object) -> RunContext:
    return replace(ctx, request=replace(ctx.request, **changes))  # type: ignore[arg-type]


def _resigned(ctx: RunContext, **changes: object) -> RunContext:
    ended = date(2026, 11, 30)
    period = EmploymentPeriod(_HIRED, ended, ended_by=_R, just_cause=False)
    return _requested(ctx, employment_period=period, **changes)


def _noticed(ctx: RunContext, **changes: object) -> RunContext:
    work = present(ctx.contract.ccnl.work_rules)
    rules = present(work.notice).model_copy(update=changes)
    work = work.model_copy(update={"notice": rules})
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": work})
    return replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))


def _rules(terms: NoticeTerms) -> NoticeRules:
    return present(terms.rules)


def test_the_elements_outside_the_tfr_include_the_average_shift_premium(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """14 of elements on 14 payments, and 24 a month of premiums with ratei.

    24 x 14 / 12 = 28, so 14 + 28 = 42.
    """

    def elements(_: object, payments: Decimal = Decimal(12)) -> Decimal:
        return payments

    monkeypatch.setattr(services, "outside_tfr", elements)
    monkeypatch.setattr(services, "shift_average_outside_tfr", lambda *_: Decimal(24))

    assert notice_terms(_context()).outside_tfr == Decimal(42)


def test_the_elements_paid_by_the_hour_are_added_to_the_monthly_pay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A CCNL that counts them adds their month to the pay."""
    monkeypatch.setattr(services, "hourly_month", lambda *_: Decimal(100))
    ctx = _context()

    counted = notice_terms(_noticed(ctx, hourly_elements=True))

    assert counted.monthly - notice_terms(ctx).monthly == Decimal(100)


def test_a_ccnl_without_work_rules_states_no_notice() -> None:
    """The terms carry no rules."""
    ctx = _context()
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": None})

    terms = notice_terms(replace(ctx, contract=replace(ctx.contract, ccnl=ccnl)))

    assert terms.rules is None
    assert terms.fixed_term is None


@pytest.mark.parametrize(
    ("options", "covered", "ccnl_id", "subsector"),
    [
        ({}, False, "turismo-federalberghi", None),
        ({"seasonal_business": "seasonal"}, True, "turismo-federalberghi", None),
        ({}, True, "pubblici-esercizi-fipe-angem", "stabilimenti_balneari"),
    ],
    ids=["ordinary", "seasonal", "covered-subsector"],
)
def test_the_closure_share_covers_a_seasonal_business(
    options: dict[str, str], covered: bool, ccnl_id: str, subsector: str | None
) -> None:
    """Pubblici esercizi art. 96 and the like: the seasonal employer."""
    employer = EmployerProfile(
        headcount=Headcount(10), options=options, subsector=subsector
    )

    terms = notice_terms(_context(ccnl_id, employer=employer))

    assert terms.closure_covered is covered


def test_the_stated_work_pattern_is_carried() -> None:
    """A notice in scheduled hours reads it."""
    pattern = WorkPattern(months=frozenset({11}))

    terms = notice_terms(_requested(_context(), work_pattern=pattern))

    assert terms.work_pattern == pattern


def test_a_fixed_term_is_sourced_by_its_ratio_clause() -> None:
    """University art. 105 c. 4: the days come from the ratio clause."""
    ratio = present(
        present(
            present(load_ccnl("universita-aran").work_rules).notice
        ).fixed_term_contract_notice
    )
    ctx = _noticed(_context(), fixed_term_contract_notice=ratio)
    contract = FixedTerm(term_ends_on=date(2026, 12, 31))

    terms = notice_terms(_requested(ctx, contract_type=contract))

    assert terms.source == ratio.provenance.location
    assert terms.fixed_term == contract


@pytest.mark.parametrize(
    ("stated", "expected"),
    [(None, 10), (20, 20)],
    ids=["keeps_the_extensions", "replaces_them"],
)
def test_a_fixed_term_resignation_takes_its_bands_first(
    stated: int | None, expected: int
) -> None:
    """The clause bands come before the CCNL ones, its extensions replace them."""
    own = NoticeBand(levels=("4",), causes=(_R,), days=7)
    base = _context()
    notice = present(present(base.contract.ccnl.work_rules).notice)
    clause = present(present(load_ccnl("bancari-abi").work_rules).notice).provenance
    resignation = FixedTermResignation(
        bands=(own,),
        training_extensions=None
        if stated is None
        else (TrainingExtension(levels=("4",), days=stated),),
        provenance=clause,
    )
    ctx = _noticed(
        base,
        fixed_term_resignation=resignation,
        training_extensions=(TrainingExtension(levels=("4",), days=10),),
    )
    contract = FixedTerm(term_ends_on=date(2026, 12, 31))

    terms = notice_terms(_resigned(ctx, contract_type=contract))

    assert _rules(terms).bands == (own, *notice.bands)
    assert [e.days for e in _rules(terms).training_extensions] == [expected]
    assert terms.permanent is True


def test_a_resigning_apprentice_is_read_at_the_first_level() -> None:
    """The CCNL that says so takes the level the apprenticeship started at."""
    ctx = _noticed(_context(), apprentice_resignation_initial_level=True)
    contract = Apprentice(
        months_elapsed=10, initial_level="6", training_ends_on=date(2028, 12, 31)
    )

    terms = notice_terms(_resigned(ctx, contract_type=contract))

    assert terms.level == "6"


def test_the_training_ends_in_the_month_of_competence() -> None:
    """Commercio, 36 months hired on 16 November 2023: 15 November 2026.

    The count is still at 35 months, so the end is recognised only because
    the run is of November 2026.
    """
    ctx = _requested(
        _context("commercio-confcommercio"),
        employment_period=EmploymentPeriod(date(2023, 11, 16), None),
        seniority=SeniorityFact.since(
            date(2023, 11, 16), SenioritySource.EMPLOYER_RECORDS
        ),
        contract_type=Apprentice(
            months_elapsed=35, track="livelli_2_5", suspension_days=()
        ),
    )

    assert notice_terms(ctx).training_ended_on == date(2026, 11, 15)


def test_the_share_in_the_tfr_leaves_out_the_elements_outside_it() -> None:
    """500 on a month of 1000 with 100 outside the TFR adds 450 to its base."""
    terms = NoticeTerms(
        rules=None,
        level="4",
        seniority=None,
        ended_on=None,
        ended_by=_D,
        just_cause=False,
        permanent=True,
        monthly=Decimal(1000),
        yearly_payments=Decimal(12),
        rule="notice",
        rule_version="1",
        outside_tfr=Decimal(100),
    )

    assert terms.in_tfr(Decimal(500)) == Decimal("450.00")


@pytest.mark.parametrize(
    ("hired", "level"), [(date(2025, 12, 31), "6"), (date(2026, 1, 1), "4")]
)
def test_the_first_level_is_read_up_to_the_hire_date_of_the_clause(
    hired: date, level: str
) -> None:
    """Gomma plastica keeps it for apprentices hired by 31 December 2025."""
    ctx = _noticed(
        _context(),
        apprentice_resignation_initial_level=True,
        apprentice_initial_level_until=date(2025, 12, 31),
    )
    contract = Apprentice(
        months_elapsed=10, initial_level="6", training_ends_on=date(2028, 12, 31)
    )
    period = EmploymentPeriod(hired, date(2026, 11, 30), ended_by=_R, just_cause=False)

    terms = notice_terms(
        _requested(ctx, employment_period=period, contract_type=contract)
    )

    assert terms.level == level


@pytest.mark.parametrize(
    ("contract", "period", "has_clause"),
    [
        (FixedTerm(term_ends_on=date(2026, 12, 31)), None, True),
        (
            FixedTerm(term_ends_on=date(2026, 12, 31)),
            EmploymentPeriod(_HIRED, _ENDED, ended_by=_D),
            True,
        ),
        (Permanent(), EmploymentPeriod(_HIRED, _ENDED, ended_by=_R), True),
        (
            FixedTerm(term_ends_on=date(2026, 12, 31)),
            EmploymentPeriod(_HIRED, _ENDED, ended_by=_R),
            False,
        ),
    ],
    ids=["no-period", "dismissal", "permanent", "no-clause"],
)
def test_other_endings_keep_the_ordinary_bands(
    contract: FixedTerm | Permanent,
    period: EmploymentPeriod | None,
    *,
    has_clause: bool,
) -> None:
    """The extra bands require a fixed term, a resignation and a clause."""
    ctx = _context(contract_type=contract, employment_period=period)
    ordinary = present(present(ctx.contract.ccnl.work_rules).notice)
    clause = FixedTermResignation(
        bands=(NoticeBand(levels=("4",), causes=(_R,), days=7),),
        provenance=ordinary.provenance,
    )
    ctx = _noticed(ctx, fixed_term_resignation=clause if has_clause else None)

    terms = notice_terms(ctx)

    assert _rules(terms).bands == ordinary.bands


def test_a_seasonal_business_reads_its_own_notice_bands() -> None:
    """Federalberghi: the seasonal band is fifteen days for every level."""
    employer = EmployerProfile(
        headcount=Headcount(10), options={"seasonal_business": "seasonal"}
    )
    terms = notice_terms(_context(employer=employer))

    (band,) = _rules(terms).bands
    assert band.days == 15
    assert "4" in band.levels


def test_independent_lodging_selects_the_housed_bands() -> None:
    """Domestic work art. 40 c. 3: thirty days in the first year."""
    ctx = _context(
        "lavoro-domestico-non-convivente",
        level="B",
        service_lodging=ServiceLodging(LodgingHeating.CENTRAL),
        weekly_hours=WeeklyHours(Decimal(40)),
    )

    terms = notice_terms(ctx)

    assert _rules(terms).bands[0].days == 30


@pytest.mark.parametrize("fixed_term", [False, True], ids=["open-ended", "fixed-term"])
def test_apprenticeship_selects_its_bands(*, fixed_term: bool) -> None:
    """A separate apprentice table replaces the ordinary table."""
    contract = Apprentice(
        months_elapsed=10,
        track="livelli_2_5",
        training_ends_on=date(2028, 12, 31),
        fixed_term=fixed_term,
    )
    ctx = _context("commercio-confcommercio", contract_type=contract)
    band = NoticeBand(levels=("4",), causes=(_R,), days=7)

    terms = notice_terms(_noticed(ctx, apprentice_bands=(band,)))

    assert _rules(terms).bands == (band,)
    assert terms.permanent is not fixed_term


@pytest.mark.parametrize(
    ("hours", "month_hours"), [(None, 172), (20, 86)], ids=["default", "half-time"]
)
def test_the_monthly_divisor_follows_the_contractual_hours(
    hours: int | None, month_hours: int
) -> None:
    """Federalberghi's divisor is 172; at 20/40 hours it is 86."""
    ctx = _context(
        weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    terms = notice_terms(ctx)

    assert terms.month_hours == Decimal(month_hours)
    assert terms.weekly_hours == (None if hours is None else Decimal(hours))


def test_the_notice_calendar_uses_the_full_time_week() -> None:
    """The terms keep the six-day week and the civil holidays used to count it."""
    terms = notice_terms(_context(full_time_week_days=6))

    assert terms.week_days == 6
    assert present(terms.holidays).is_holiday(date(2026, 12, 25))


def test_the_worker_category_is_available_for_band_selection() -> None:
    """The worker's stated category travels with the wage level."""
    terms = notice_terms(_context(category=WorkerCategory.IMPIEGATO))

    assert terms.category is WorkerCategory.IMPIEGATO


def test_notice_terms_use_the_table_for_the_stated_role() -> None:
    """ABI's 2019 integration cohort reads table 3A1 instead of 1e2A."""
    roles = frozenset({"integration_2019"})
    ctx = _context("bancari-abi", level="1e2A", roles=roles)

    terms = notice_terms(ctx)

    assert terms.level == "3A1"
    assert terms.roles == roles


def test_missing_subsector_leaves_the_notice_regime_unknown() -> None:
    """Servizi ambientali art. 69: the dismissal table depends on the employer."""
    period = EmploymentPeriod(_HIRED, _ENDED, ended_by=_D, just_cause=False)
    ctx = _context("igiene-ambientale-utilitalia", level="C1", employment_period=period)

    assert notice_terms(ctx).regime_unknown is True


@pytest.mark.parametrize("has_period", [True, False], ids=["matching-end", "no-period"])
def test_survivor_eligibility_comes_from_the_settlement(*, has_period: bool) -> None:
    """Carry the survivor eligibility from the TFR event, even without a period."""
    period = (
        EmploymentPeriod(_HIRED, _ENDED, ended_by=TerminationCause.DEATH)
        if has_period
        else None
    )
    event = TerminationTFREvent(_ENDED, eligible_death_survivor=True)
    ctx = _context(employment_period=period, events=(event,))

    assert notice_terms(ctx).eligible_death_survivor is True


@pytest.mark.parametrize(
    ("has_ruleset", "rule_id", "version"),
    [
        (True, "ccnl/hotel-notice", "2026.2"),
        (False, "ccnl/turismo-federalberghi", "2026"),
    ],
    ids=["catalog-identity", "competence-year-fallback"],
)
def test_notice_provenance_uses_the_ruleset_or_competence_year(
    has_ruleset: bool, rule_id: str, version: str
) -> None:
    """Use the ruleset identity when stated, not the CCNL slug and run year."""
    ctx = _context()
    ccnl = ctx.contract.ccnl
    ruleset = present(ccnl.ruleset).model_copy(update={"id": "ccnl/hotel-notice"})
    ccnl = ccnl.model_copy(update={"ruleset": ruleset if has_ruleset else None})

    terms = notice_terms(replace(ctx, contract=replace(ctx.contract, ccnl=ccnl)))

    assert terms.rule == f"{rule_id}:work_rules.notice"
    assert terms.rule_version == version


@pytest.mark.parametrize(
    ("field", "cause", "clause"),
    [
        ("absences", _D, {"suspended_on": (_D,)}),
        ("open_absences", _R, {"open_on_resignation": True}),
        ("deferral", _D, {"start_deferred_on_dismissal": True}),
    ],
    ids=["suspension", "open-resignation", "deferred-start"],
)
def test_notice_terms_keep_sickness_dates_for_the_applicable_clause(
    field: str, cause: TerminationCause, clause: dict[str, object]
) -> None:
    """A sickness certificate supplies both inclusive dates to the notice clause."""
    first, last = date(2026, 11, 9), date(2026, 11, 11)
    episode = SicknessEpisode("certificate", first, last)
    period = EmploymentPeriod(_HIRED, _ENDED, ended_by=cause, just_cause=False)
    ctx = _context(employment_period=period, events=(episode,))
    ctx = _noticed(ctx, suspended_by=(NoticeAbsence.SICKNESS,), **clause)

    terms = notice_terms(ctx)

    assert getattr(terms, field) == ((first, last),)


def _with_closing_base(ctx: RunContext, base: int) -> RunContext:
    """Give the notice a closing pay chain with only base pay.

    Returns:
        The run context with the given base and no seniority or allowances.
    """
    chain = MonthlyPayChain(Decimal(base), Decimal(0), ())
    month_chains = replace(ctx.month_chains, month=chain, full_time=chain)
    return replace(ctx, month_chains=month_chains)


def test_free_board_counts_in_monthly_pay_but_not_in_the_extra_months() -> None:
    """Commercio values board with lodging at half of 1,200: 600 once a month.

    Monthly pay is 1,200 + 600; the two extra months leave out 2 x 600.
    """
    event = BoardTakenEvent(_ENDED, live_in="board_and_lodging", live_in_charged=False)
    ctx = _with_closing_base(_context("commercio-confcommercio", events=(event,)), 1200)

    terms = notice_terms(ctx)

    assert terms.monthly == Decimal(1800)
    assert terms.extra_unpaid == Decimal(1200)


def test_service_lodging_in_kind_is_added_to_notice_pay() -> None:
    """Portieri art. 132 c. 3: lodging, energy and central heating enter art. 2121 pay.

    A1 and A2 have the same salary. Besides its art. 46 on-call allowance of
    12.52, A2 adds 19.34 + 1.72 + 1.72 = 22.78 in lodging benefits.
    """
    ccnl_id = "portieri-fabbricati-confedilizia"
    ordinary = _context(ccnl_id, level="A1")
    housed = _context(
        ccnl_id, level="A2", service_lodging=ServiceLodging(LodgingHeating.CENTRAL)
    )

    difference = notice_terms(housed).monthly - notice_terms(ordinary).monthly

    assert difference - Decimal("12.52") == Decimal("22.78")


def test_a_cash_allowance_increases_notice_pay() -> None:
    """A recurring individual cash allowance enters monthly pay in full."""
    allowance = IndividualElement("fixed_bonus", Decimal(20), absorbable=False)
    ctx = _context(individual_elements=(allowance,))

    assert notice_terms(ctx).monthly - notice_terms(_context()).monthly == Decimal(20)


def test_notice_pay_reads_the_three_year_commission_average() -> None:
    """Art. 2121 c.c.: add 90 for notice, not the twelve-month average of 30."""
    facts = CommissionFacts(
        notice_average=Decimal(90), twelve_month_average=Decimal(30)
    )
    ctx = _with_closing_base(
        _context("commercio-confcommercio", commission=facts), 1200
    )

    assert notice_terms(ctx).monthly == Decimal(1290)


def test_the_shift_average_counts_in_monthly_pay_even_without_extra_months() -> None:
    """10% of 1,200 adds 120 each month; two extra months leave out 240."""
    ctx = _with_closing_base(_context(roles=frozenset({"shift_worker"})), 1200)
    ccnl = ctx.contract.ccnl
    work = present(ccnl.work_rules)
    shift = ShiftAverage(
        rates={"shift_worker": Decimal("0.10")},
        provenance=present(work.notice).provenance,
    )
    work = work.model_copy(update={"shift_averages": (shift,)})
    ccnl = ccnl.model_copy(update={"work_rules": work})

    terms = notice_terms(replace(ctx, contract=replace(ctx.contract, ccnl=ccnl)))

    assert terms.monthly == Decimal(1320)
    assert terms.extra_unpaid == Decimal(240)


def test_an_average_only_the_notice_holds_takes_no_ratei() -> None:
    """Sanità privata art. 72: 1,200 and 90, the thirteenth on the 1,200 alone."""
    facts = CommissionFacts(notice_average=Decimal(90))
    hospital = "sanita-privata-aiop-aris"
    stated = _with_closing_base(_context(hospital, level="C", commission=facts), 1200)
    unstated = _with_closing_base(_context(hospital, level="C"), 1200)

    terms, without = notice_terms(stated), notice_terms(unstated)

    assert (terms.monthly, terms.extra_unpaid) == (Decimal(1290), Decimal(90))
    assert (without.monthly, without.extra_unpaid) == (Decimal(1200), Decimal(0))
    assert terms.monthly_with_ratei - without.monthly_with_ratei == Decimal(90)
