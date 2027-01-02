"""The daily-quota method of a sick day, read from the CCNL work rules."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, TypedDict
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.weekly.rules import weekly_divisor
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness import services
from italian_payroll_engine.sickness.event.rules import on_event_base
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.owed.models import OwedSickPay
from italian_payroll_engine.sickness.services import _method
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_MARCH = date(2026, 3, 1)
_FEB = SicknessEpisode("feb", date(2026, 2, 20), date(2026, 2, 21))


class _QuotaOptions(TypedDict, total=False):
    """Optional pay schedule inputs for the quota cases."""

    partial: bool
    weekly_hours: Decimal
    week_days: int


def test_a_ccnl_without_work_rules_has_no_sick_day_method() -> None:
    """No sickness nor absence rules: no daily-quota method."""
    ccnl = load_ccnl("commercio-confcommercio").model_copy(update={"work_rules": None})
    assert _method(ccnl) is None


def test_the_sickness_rule_sets_the_quota_of_a_whole_month_only() -> None:
    """Gomma: 1/26 for sickness, the working days of the month for its pay."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    assert _method(ccnl) is DailyDivisorMethod.BY_26
    assert _method(ccnl, partial=True) is DailyDivisorMethod.BY_MONTH_HOURS


def test_a_sickness_quota_beside_a_fixed_one_holds_in_a_partial_month() -> None:
    """Domestic work: thirtieths for sickness, 1/26 for the absences."""
    ccnl = load_ccnl("lavoro-domestico-convivente")
    assert _method(ccnl) is DailyDivisorMethod.BY_30
    assert _method(ccnl, partial=True) is DailyDivisorMethod.BY_30


@pytest.mark.parametrize("omit_sickness", [False, True])
def test_without_a_sickness_quota_the_absence_rule_sets_it(
    *, omit_sickness: bool
) -> None:
    """Multiservizi uses 1/22 even without a sickness clause at all."""
    ccnl = load_ccnl("multiservizi-anip")
    if omit_sickness:
        work = present(ccnl.work_rules).model_copy(update={"sickness_rules": None})
        ccnl = ccnl.model_copy(update={"work_rules": work})
    assert _method(ccnl) is DailyDivisorMethod.BY_22


@pytest.mark.parametrize(
    ("slug", "options", "expected"),
    [
        (
            "gomma-plastica-federazione-gomma-plastica",
            {"partial": True},
            DailyQuota(DailyDivisorMethod.BY_MONTH_HOURS, Decimal(23), rest_day=5),
        ),
        (
            "gomma-plastica-federazione-gomma-plastica",
            {},
            DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), rest_day=5),
        ),
        (
            "gas-acqua-utilitalia",
            {"weekly_hours": Decimal("41.75"), "week_days": 5},
            DailyQuota(DailyDivisorMethod.BY_22, Decimal(20), rest_day=5),
        ),
        (
            "gas-acqua-utilitalia",
            {"weekly_hours": Decimal("41.75")},
            DailyQuota(
                DailyDivisorMethod.BY_26, Decimal(24), rest_day=5, week_assumed=True
            ),
        ),
        (
            "edilizia-ance",
            {},
            DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(173), Decimal(8), 5),
        ),
    ],
)
def test_quota_preserves_the_work_schedule(
    slug: str, options: _QuotaOptions, expected: DailyQuota
) -> None:
    """March has 23 Sunday-to-Thursday days; 167 / 41.75 = 4."""
    assert services._quota(load_ccnl(slug), _MARCH, 5, **options) == expected


def test_hourly_quota_requires_a_dated_divisor_and_daily_hours() -> None:
    """A 173-hour divisor still needs a daily-hours clause to price one day."""
    ccnl = load_ccnl("edilizia-ance")
    assert services._quota(ccnl, date(1900, 1, 1), 5) is None
    work = present(ccnl.work_rules)
    sickness = present(work.sickness_rules).model_copy(
        update={
            "daily_divisor_method": DailyDivisorMethod.BY_HOURLY,
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "absence_rules": None,
                    "sickness_rules": sickness,
                }
            )
        }
    )
    assert services._quota(ccnl, _MARCH, 5) is None


@pytest.mark.parametrize("level", ["", "sample"])
def test_weekly_quota_forwards_the_level(
    level: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An omitted level stays empty; a stated level reaches the schedule lookup."""
    ccnl = load_ccnl("gas-acqua-utilitalia")
    weekly = Mock(wraps=weekly_divisor)
    monkeypatch.setattr(services, "weekly_divisor", weekly)
    if level:
        services._quota(ccnl, _MARCH, 6, level=level)
    else:
        services._quota(ccnl, _MARCH, 6)
    weekly.assert_called_once_with(
        ccnl, present(ccnl.work_rules).absence_rules, _MARCH, level, None, None
    )


@pytest.fixture
def context() -> RunContext:
    """Build an ordinary March run with the worker category stated.

    Returns:
        The normalised March run context.
    """
    req = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        seniority=new_hire(),
        category=WorkerCategory.OPERAIO,
    )
    return build_context(req, bundled_repository(), bundled_policies())


def test_employee_rate_includes_only_the_workers_fund_share(
    context: RunContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INPS 9.49% and fund 0.15% give 9.64%, not including employer 0.45%."""
    fund = object()
    covered = Mock(return_value=fund)
    owed = Mock(return_value=(Decimal(".0015"), Decimal(".0045")))
    resolve = Mock(wraps=resolve_rates)
    monkeypatch.setattr(services, "covered_fund", covered)
    monkeypatch.setattr(services, "owed_rates", owed)
    monkeypatch.setattr(services, "resolve_rates", resolve)
    contract = context.request.contract_type
    category = WorkerCategory.OPERAIO
    year_rules = context.contract.year_rules
    assert services._employee_rate(context) == Decimal(".0964")
    covered.assert_called_once_with(context)
    owed.assert_called_once_with(fund, contract, category)
    resolve.assert_called_once_with(year_rules, contract, category)
    owed.return_value = None
    assert services._employee_rate(context) == Decimal(".0949")
    domestic = replace(
        context.contract, year_rules=year_rules.model_copy(update={"inps": None})
    )
    assert services._employee_rate(replace(context, contract=domestic)) == Decimal(0)


def test_holidays_include_sundays_worked_under_the_sickness_clause(
    context: RunContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A worked Sunday supplements the weekday coverage rather than replacing it."""
    rules = present(present(context.contract.ccnl.work_rules).sickness_rules)
    sunday = date(2026, 3, 8)
    monday = date(2026, 3, 9)
    worked = Mock(return_value=frozenset({sunday}))
    monkeypatch.setattr(services, "worked_sundays", worked)
    monkeypatch.setattr(
        services, "covered_holidays", Mock(return_value=frozenset({monday}))
    )
    assert services._holidays(context, rules) == {sunday, monday}
    worked.assert_called_once_with(context, present(rules.holiday))


@pytest.mark.parametrize(
    ("slug", "level", "with_work", "inps_slot"),
    [
        ("metalmeccanico-federmeccanica", "C3", True, "bands"),
        ("metalmeccanico-federmeccanica", "C3", False, "bands"),
        ("pubblici-esercizi-fipe-angem", "4", True, "regimes[pubblici_esercizi]"),
    ],
)
def test_sickness_rules_cite_the_dated_provenance(
    context: RunContext, slug: str, level: str, inps_slot: str, *, with_work: bool
) -> None:
    """Keep both CCNL slots and cite the named INPS regime rather than general bands."""
    req = replace(context.request, ccnl_id=slug, level_code=level)
    ctx = build_context(req, context.repo, bundled_policies())
    ccnl = ctx.contract.ccnl
    work = present(ccnl.work_rules)
    if not with_work:
        ccnl = ccnl.model_copy(update={"work_rules": None})
        ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    sickness, absence, inps = services.sickness_rules(ctx)
    assert sickness == (
        f"ccnl/{slug}:work_rules.sickness_rules",
        present(work.sickness_rules).provenance if with_work else None,
    )
    assert absence == (
        f"ccnl/{slug}:work_rules.absence_rules",
        present(work.absence_rules).provenance if with_work else None,
    )
    assert inps[0] == f"inps/sick-pay-rates:{inps_slot}"


def _seasonal_context(context: RunContext) -> RunContext:
    """Add earlier sickness and a synthetic seasonal clause with a named regime.

    Returns:
        The seasonal run context.
    """
    opening = replace(
        context.opening,
        accrual=replace(context.opening.accrual, sickness_episodes=(_FEB,)),
    )
    ccnl = context.contract.ccnl
    work = present(ccnl.work_rules)
    rules = present(work.sickness_rules).model_copy(
        update={"inps_regime": "spettacolo", "seasonal_advanced": True}
    )
    ccnl = ccnl.model_copy(
        update={
            "ruleset": present(ccnl.ruleset).model_copy(update={"id": "ccnl/alias"}),
            "work_rules": work.model_copy(update={"sickness_rules": rules}),
        }
    )
    return replace(
        context,
        contract=replace(context.contract, ccnl=ccnl),
        request=replace(
            context.request,
            opening_state=opening,
            contract_type=FixedTerm(peak_period=True),
        ),
        worker_category=None,
    )


def test_terms_preserve_inputs_and_assembled_pay_facts(
    context: RunContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Wire the March run, earlier illness, and distinct pay sources without loss."""
    context = _seasonal_context(context)
    ccnl = context.contract.ccnl
    rules = present(present(ccnl.work_rules).sickness_rules)
    additions = present(
        present(load_ccnl("panificazione-assipan").work_rules).sickness_rules
    ).no_fund_additions
    assert additions is not None
    additions_for = Mock(return_value=additions)
    regime_base = Mock(return_value=None)
    owed = Mock(return_value=Decimal(0))
    wages = Mock(return_value={2025: Decimal(72)})
    category_cover = Mock(return_value=None)
    event_base = Mock(wraps=on_event_base)
    quota = Mock(wraps=services._quota)
    short = object()
    for name, spy in {
        "on_event_base": event_base,
        "_quota": quota,
        "applied_rules": Mock(return_value=(rules, short)),
        "no_fund_additions": additions_for,
        "daily_base": regime_base,
        "pay_share": owed,
        "derived_wages": wages,
        "inps_cover": category_cover,
        "run_pay_share": Mock(return_value=Decimal(7)),
        "run_shift_average": Mock(return_value=Decimal(11)),
        "piecework_by_day": Mock(return_value={_MARCH: Decimal(19)}),
        "section_unstated": Mock(return_value=True),
    }.items():
        monkeypatch.setattr(services, name, spy)
    result = services.sickness_terms(context)
    assert result.employed == (_MARCH, date(2026, 3, 31))
    assert result.history.episodes == (_FEB,)
    assert result.rule == "ccnl/alias:work_rules.sickness_rules.no_fund_additions"
    assert result.rule_version == present(ccnl.ruleset).version
    assert result.source == additions.provenance.location
    assert result.quota == DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
    assert (result.cover_fact, result.short_unstated) == ("category", short)
    assert (result.fixed_term, result.apprentice, result.paid_by_the_hour) == (
        True,
        False,
        False,
    )
    assert (result.fund_unstated, result.section_unstated) == (False, True)
    assert result.employee_rate == Decimal(".0949")
    assert result.holidays == context.repo.load_national_holidays()
    assert (result.reference_wages, result.agreed_share, result.piecework) == (
        {2025: Decimal(72)},
        Decimal(18),
        {_MARCH: Decimal(19)},
    )
    assert result.notice_sickness == present(ccnl.work_rules).notice_sickness
    pay = present(result.rules)
    assert pay.inps is not None
    assert (pay.inps_cover, pay.indemnity_additions, pay.seasonal_direct) == (
        None,
        additions,
        False,
    )
    assert pay.holidays == services._holidays(context, pay.ccnl)
    additions_for.assert_called_once_with(rules, context)
    wages.assert_called_once_with(context, rules, fixed_term=True)
    owed.assert_called_once_with(context.regular_chain, rules.owed)
    regime_base.assert_called_once_with(context, "spettacolo")
    event_base.assert_called_once_with(rules, context.regular_chain)
    quota.assert_called_once_with(
        ccnl,
        _MARCH,
        6,
        partial=False,
        level="C3",
        weekly_hours=(
            None
            if context.request.full_time_weekly_hours is None
            else context.request.full_time_weekly_hours.value
        ),
        week_days=context.request.full_time_week_days,
    )


def test_terms_retain_hourly_apprenticeship_and_notice(context: RunContext) -> None:
    """The terms keep hourly status, apprenticeship, and an available notice clause."""
    notice = present(
        present(load_ccnl("informatica-pmi-unimatica").work_rules).notice_sickness
    )
    ccnl = context.contract.ccnl
    work = present(ccnl.work_rules).model_copy(update={"notice_sickness": notice})
    hourly = replace(
        context,
        contract=replace(
            context.contract, ccnl=ccnl.model_copy(update={"work_rules": work})
        ),
        request=replace(context.request, contract_type=Apprentice(months_elapsed=6)),
        proration=replace(
            context.proration, hourly=HourlyBasis(Decimal(120), Decimal(173))
        ),
    )
    terms = services.sickness_terms(hourly)
    assert (terms.apprentice, terms.paid_by_the_hour, terms.notice_sickness) == (
        True,
        True,
        notice,
    )


@pytest.mark.parametrize(("count", "rate"), [(25, Decimal(0)), (26, Decimal(1))])
def test_terms_apply_the_inps_only_headcount_threshold(
    context: RunContext, count: int, rate: Decimal
) -> None:
    """The employer's size changes the post-waiting-day rate, not carenza."""
    ordinary = present(present(context.contract.ccnl.work_rules).sickness_rules)
    clause = ordinary.model_copy(
        update={
            "inps_only_below_headcount": 26,
            "carenza_integration_rate": Decimal("0.5"),
            "full_pay_integration_rate": Decimal(1),
        }
    )
    ctx = _with_clause(context, clause)
    ctx = replace(
        ctx,
        request=replace(
            ctx.request, employer=EmployerProfile(headcount=Headcount(count))
        ),
    )
    applied = present(services.sickness_terms(ctx).rules).ccnl

    assert applied.full_pay_integration_rate == rate
    assert applied.carenza_integration_rate == Decimal("0.5")


@pytest.mark.parametrize(
    ("contract", "hours", "expected"),
    [(Permanent(), 40, "16.53"), (Permanent(), 20, "8.265"), (FixedTerm(), 20, "0")],
)
def test_reduced_exclusion_scales_with_contracted_hours_for_permanent_staff(
    context: RunContext, contract: Permanent | FixedTerm, hours: int, expected: str
) -> None:
    """The selected rule sizes only the reduced permanent worker target."""
    ordinary = present(present(context.contract.ccnl.work_rules).sickness_rules)
    clause = ordinary.model_copy(
        update={
            "cumulation": SicknessCumulation(
                window_years=1,
                reduced_monthly_exclusion=Decimal("16.53"),
                reduced_integration_rate=Decimal("0.5"),
                bands=(
                    SicknessSeniorityBand(
                        seniority_months_from=0, full_pay_days=180, comporto_days=540
                    ),
                ),
            ),
        }
    )
    ctx = _with_clause(context, clause)
    request = replace(
        ctx.request,
        contract_type=contract,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert services.sickness_terms(
        replace(ctx, request=request)
    ).reduced_monthly_exclusion == Decimal(expected)


def test_terms_without_work_rules_have_no_sickness_rules(context: RunContext) -> None:
    """Removing the work rules removes the quota, rate bands and regime base."""
    ccnl = context.contract.ccnl.model_copy(
        update={"work_rules": None, "ruleset": None}
    )
    result = services.sickness_terms(
        replace(context, contract=replace(context.contract, ccnl=ccnl))
    )
    assert (result.rules, result.quota, result.daily_base) == (None, None, None)
    assert result.rule == "ccnl/metalmeccanico-federmeccanica:work_rules.sickness_rules"
    assert result.rule_version == "2026"
    assert result.cover_fact is None


def _with_clause(context: RunContext, rules: SicknessRules) -> RunContext:
    """Install a synthetic sickness clause on the ordinary test agreement.

    Returns:
        The run context with the supplied clause.
    """
    ccnl = context.contract.ccnl
    work = present(ccnl.work_rules).model_copy(update={"sickness_rules": rules})
    return replace(
        context,
        contract=replace(
            context.contract, ccnl=ccnl.model_copy(update={"work_rules": work})
        ),
    )


def test_terms_use_stated_full_time_hours_and_days_for_the_weekly_quota(
    context: RunContext,
) -> None:
    """Gas-Acqua: 167 monthly hours / 41.75 weekly hours * five days = 20."""
    req = replace(
        context.request,
        ccnl_id="gas-acqua-utilitalia",
        level_code="5",
        full_time_weekly_hours=WeeklyHours(Decimal("41.75")),
        full_time_week_days=5,
    )
    ctx = build_context(req, context.repo, bundled_policies())
    assert services.sickness_terms(ctx).quota == DailyQuota(
        DailyDivisorMethod.BY_22, Decimal(20)
    )


def test_terms_allocate_all_divisor_dates_of_a_missed_vertical_week(
    context: RunContext,
) -> None:
    """Missing Monday through Wednesday misses the whole six-quota workweek."""
    monday, tuesday, wednesday = (date(2026, 3, n) for n in (9, 10, 11))
    req = replace(
        context.request,
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=WorkPattern((Decimal(8),) * 3 + (Decimal(0),) * 4),
        events=(SicknessEpisode("week", monday, wednesday),),
    )
    ctx = build_context(req, context.repo, bundled_policies())
    assert present(services.sickness_terms(ctx).quota).ordinary_days == {
        monday: (monday,),
        tuesday: (tuesday,),
        wednesday: (wednesday, date(2026, 3, 12), date(2026, 3, 13), date(2026, 3, 14)),
    }


def test_terms_leave_no_employed_span_in_a_regular_month_off(
    context: RunContext,
) -> None:
    """A regular vertical part-time run outside the worked months posts no pay."""
    req = replace(context.request, work_pattern=WorkPattern(months=frozenset({1, 2})))
    ctx = build_context(req, context.repo, bundled_policies())
    assert services.sickness_terms(ctx).employed is None


@pytest.mark.parametrize("fixed_term", [False, True], ids=["permanent", "fixed-term"])
def test_terms_apply_the_fixed_term_limit_only_to_fixed_term_workers(
    context: RunContext, *, fixed_term: bool
) -> None:
    """Both terms and the daily pay rules carry the statutory distinction."""
    req = replace(
        context.request, contract_type=FixedTerm() if fixed_term else Permanent()
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert terms.fixed_term is fixed_term
    assert present(terms.rules).fixed_term is fixed_term


def test_terms_preserve_the_sickness_workers_hire_date(context: RunContext) -> None:
    """Service-dependent limits read the worker's hire date, not the empty default."""
    hired = date(2025, 1, 1)
    req = replace(context.request, employment_period=EmploymentPeriod(hired))
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert present(terms.rules).worker.hired_on == hired


def test_terms_use_the_named_inps_rate(context: RunContext) -> None:
    """Public premises use 80% from the fourth day in place of the general 50%."""
    req = replace(
        context.request, ccnl_id="pubblici-esercizi-fipe-angem", level_code="4"
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert present(terms.rules).inps.band_rate(4) == Decimal("0.80")


def test_terms_assign_the_seasonal_indemnity_to_inps(context: RunContext) -> None:
    """Public premises do not advance the insurer's share on a peak-period contract."""
    req = replace(
        context.request,
        ccnl_id="pubblici-esercizi-fipe-angem",
        level_code="4",
        contract_type=FixedTerm(peak_period=True),
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert present(terms.rules).seasonal_direct is True


@pytest.mark.parametrize(
    ("category", "apprentice", "insured", "missing_fact"),
    [
        (WorkerCategory.OPERAIO, False, True, None),
        (None, False, None, "category"),
        (None, True, True, None),
    ],
    ids=["covered-industrial-worker", "unknown-category", "covered-apprentice"],
)
def test_terms_ask_for_category_only_when_it_is_needed_for_inps_cover(
    context: RunContext,
    category: WorkerCategory | None,
    insured: bool | None,
    missing_fact: str | None,
    *,
    apprentice: bool,
) -> None:
    """Industry covers operai and apprentices without asking for more facts."""
    req = replace(
        context.request,
        category=category,
        contract_type=(
            Apprentice(months_elapsed=6, track="professionalizzante_36")
            if apprentice
            else Permanent()
        ),
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert present(terms.rules).inps_cover is insured
    assert terms.cover_fact == missing_fact
    assert terms.category is category


def test_terms_exclude_the_disallowed_monthly_element_from_sick_pay(
    context: RunContext,
) -> None:
    """Exclude the EUR 2158.26 bonus equal to C3's minimum: half the pay remains."""
    req = replace(
        context.request,
        individual_elements=(IndividualElement("bonus", Decimal("2158.26")),),
    )
    ctx = build_context(req, context.repo, bundled_policies())
    rules = present(present(ctx.contract.ccnl.work_rules).sickness_rules)
    amended = rules.model_copy(update={"owed": OwedSickPay(excluded=("bonus",))})
    terms = services.sickness_terms(_with_clause(ctx, amended))
    assert present(terms.rules).pay_share == Decimal("0.5")


@pytest.mark.parametrize(
    ("member", "waiting_rate", "unstated"),
    [(True, "0", False), (False, "0.80", False), (None, "0", True)],
    ids=["fund-pays", "employer-pays", "membership-unknown"],
)
def test_terms_choose_the_payer_of_the_agricultural_fund_integration(
    context: RunContext, member: bool | None, waiting_rate: str, *, unstated: bool
) -> None:
    """Art. 12(c): only a confirmed non-member employer owes the 80% waiting target."""
    req = replace(
        context.request,
        ccnl_id="cooperative-consorzi-agricoli",
        level_code="4",
        employer=replace(context.request.employer, extra_legem_fund_member=member),
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert present(terms.rules).ccnl.carenza_integration_rate == Decimal(waiting_rate)
    assert terms.fund_unstated is unstated


@pytest.mark.parametrize("fixed_term", [False, True], ids=["permanent", "fixed-term"])
def test_terms_derive_the_february_daily_wage_only_for_permanent_agricultural_workers(
    context: RunContext, *, fixed_term: bool
) -> None:
    """Level 4 on 1 February: EUR 1719.73 / 26 = EUR 66.14, for OTI only."""
    req = replace(
        context.request,
        ccnl_id="cooperative-consorzi-agricoli",
        level_code="4",
        employer=replace(context.request.employer, extra_legem_fund_member=False),
        contract_type=FixedTerm() if fixed_term else Permanent(),
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert terms.reference_wages == ({} if fixed_term else {2026: Decimal("66.14")})


def test_terms_keep_the_contract_hours_and_full_time_wage_for_hourly_sick_pay(
    context: RunContext,
) -> None:
    """The 24-hour contract keeps the full-time C3 minimum to avoid scaling twice."""
    req = replace(
        context.request,
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert terms.weekly_hours == Decimal(24)
    assert present(terms.hourly_chain).base == Decimal("2158.26")


def test_terms_supply_the_annual_monthly_payments_for_the_inps_base(
    context: RunContext,
) -> None:
    """Federmeccanica has twelve ordinary payments and a thirteenth."""
    terms = services.sickness_terms(context)
    assert present(present(terms.monthly_payments).period_at(_MARCH)).value == Decimal(
        13
    )


def test_terms_cite_the_ordinary_sickness_clause_without_fund_additions(
    context: RunContext,
) -> None:
    """The ordinary clause supplies its source when no fund addition replaces it."""
    rules = present(present(context.contract.ccnl.work_rules).sickness_rules)
    assert services.sickness_terms(context).source == present(rules.provenance).location


def test_holidays_include_the_employers_weekday_patron_saint(
    context: RunContext,
) -> None:
    """Federmeccanica tops up the local patron saint on a weekday under Art. 9(c)."""
    req = replace(
        context.request,
        employer=replace(context.request.employer, patron_saint_day="03-09"),
    )
    ctx = build_context(req, context.repo, bundled_policies())
    rules = present(present(ctx.contract.ccnl.work_rules).sickness_rules)
    assert date(2026, 3, 9) in services._holidays(ctx, rules)


@pytest.mark.parametrize(
    "category", [None, WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO]
)
def test_terms_report_category_specific_holidays_only_for_an_unknown_category(
    context: RunContext,
    category: WorkerCategory | None,
) -> None:
    """Terme's operaio clause, not its general clause, covers the patron saint."""
    req = replace(
        context.request,
        ccnl_id="aziende-termali-federterme",
        level_code="4",
        category=category,
        employer=replace(context.request.employer, patron_saint_day="03-09"),
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert terms.category_holidays == (
        frozenset({date(year, 3, 9) for year in (2024, 2026)})
        if category is None
        else frozenset()
    )


@pytest.mark.parametrize("legacy_section", [None, False, True])
def test_terms_report_only_an_unstated_legacy_section(
    context: RunContext, legacy_section: bool | None
) -> None:
    """Logistica pays carried-forward employers differently, so silence matters."""
    req = replace(
        context.request,
        ccnl_id="logistica-trasporto-confetra",
        level_code="3",
        employer=replace(
            context.request.employer, legacy_section_applicable=legacy_section
        ),
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert terms.section_unstated is (legacy_section is None)


def test_terms_preserve_the_thermal_cure_rule(context: RunContext) -> None:
    """Logistica covers at most 14 cure days at 90%."""
    req = replace(
        context.request, ccnl_id="logistica-trasporto-confetra", level_code="3"
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    clause = present(terms.thermal_cure)
    assert (clause.max_days, clause.rate) == (14, Decimal("0.90"))


def test_terms_recognise_notice_on_resignation_without_just_cause(
    context: RunContext,
) -> None:
    """A resignation not for just cause opens notice, whose sickness can suspend it."""
    period = EmploymentPeriod(
        date(2025, 1, 1), date(2026, 3, 27), TerminationCause.RESIGNATION
    )
    req = replace(
        context.request,
        run=PayrollRun(RunKind.TERMINATION, month=3, year=2026),
        employment_period=period,
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert terms.notice_due is True


def test_terms_keep_the_workers_stated_roles(context: RunContext) -> None:
    """Sickness clause selection can read a nonempty role set from the terms."""
    req = replace(
        context.request, roles=frozenset({"certified_disability"}), category=None
    )
    terms = services.sickness_terms(
        build_context(req, context.repo, bundled_policies())
    )
    assert terms.roles == frozenset({"certified_disability"})
