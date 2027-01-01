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
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness import services
from italian_payroll_engine.sickness.event.rules import on_event_base
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.services import _method
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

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


def test_without_a_sickness_quota_the_absence_rule_sets_it() -> None:
    """Multiservizi: 1/22 for both."""
    ccnl = load_ccnl("multiservizi-anip")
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


@pytest.mark.parametrize("with_work", [True, False])
def test_sickness_rules_cite_the_dated_provenance(
    context: RunContext, with_work: bool
) -> None:
    """The two CCNL rule slots are stable whether or not work rules exist."""
    ccnl = context.contract.ccnl
    work = present(ccnl.work_rules)
    if not with_work:
        ccnl = ccnl.model_copy(update={"work_rules": None})
        context = replace(context, contract=replace(context.contract, ccnl=ccnl))
    sickness, absence, inps = services.sickness_rules(context)
    assert sickness == (
        "ccnl/metalmeccanico-federmeccanica:work_rules.sickness_rules",
        present(work.sickness_rules).provenance if with_work else None,
    )
    assert absence == (
        "ccnl/metalmeccanico-federmeccanica:work_rules.absence_rules",
        present(work.absence_rules).provenance if with_work else None,
    )
    assert inps[0] == "inps/sick-pay-rates:bands"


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
