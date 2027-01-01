"""Direct cases for the independently sourced unpaid-day quota."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_UP, Decimal, localcontext
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.day.rules import (
    _matches_roles,
    day_method,
    day_units,
    unpaid_day,
)
from italian_payroll_engine.absence.decision.rules import absence_decision
from italian_payroll_engine.absence.models import (
    AbsenceRules,
    DailyDivisorMethod,
    UnpaidDay,
    UnpaidDayMethod,
)
from italian_payroll_engine.absence.policies import applied_rules, resolve_absence
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.hourly.validators import Unstated

if TYPE_CHECKING:
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


_DAY = date(2026, 3, 10)
_EVENT = AbsenceEvent(_DAY, Decimal(8), working_days=1)
_BASE = Decimal(2000)
_CHAIN = MonthlyPayChain(_BASE, Decimal(0), ())
_CCNL = load_ccnl("commercio-confcommercio")


def _provenance() -> RuleProvenance:
    assert _CCNL.work_rules is not None
    rules = _CCNL.work_rules.absence_rules
    assert rules is not None
    assert rules.provenance is not None
    return rules.provenance


def _clause(method: UnpaidDayMethod, divisor: int = 1) -> UnpaidDay:
    return UnpaidDay(method=method, divisor=Decimal(divisor), provenance=_provenance())


def _terms(clause: UnpaidDay) -> HourlyTerms:
    work = _CCNL.work_rules
    assert work is not None
    assert work.absence_rules is not None
    rules = work.absence_rules.model_copy(update={"unpaid_day": (clause,)})
    own = _CCNL.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": rules})}
    )
    return HourlyTerms(
        ccnl=own,
        chain=_CHAIN,
        full_time_week_days=5,
        full_time_weekly_hours=Decimal(40),
    )


def test_scope_verification_and_order() -> None:
    """The feature is off by default; a specific clause precedes a general one."""
    general = _clause(UnpaidDayMethod.HOURS, 173)
    permit = _clause(UnpaidDayMethod.FIXED_DAYS, 25).model_copy(
        update={"reason": "permit"}
    )
    rules = AbsenceRules(unpaid_day=(permit, general))
    assert unpaid_day(_EVENT, None) is None
    assert unpaid_day(_EVENT, AbsenceRules()) is None
    assert unpaid_day(replace(_EVENT, working_days=None), rules) is None
    assert unpaid_day(_EVENT, rules) is general
    assert unpaid_day(replace(_EVENT, reason="permit"), rules) is permit
    pending = permit.model_copy(
        update={
            "provenance": permit.provenance.model_copy(
                update={"status": ProvenanceStatus.DERIVED}
            )
        }
    )
    assert (
        unpaid_day(
            replace(_EVENT, reason="permit"),
            AbsenceRules(unpaid_day=(pending, general)),
        )
        is None
    )


@pytest.mark.parametrize(
    ("method", "divisor", "days", "expected"),
    [
        (UnpaidDayMethod.HOURS, 173, 5, DailyDivisorMethod.BY_HOURLY),
        (UnpaidDayMethod.MONTH_HOURS, 175, 5, DailyDivisorMethod.BY_MONTH_HOURS),
        (UnpaidDayMethod.FIXED_DAYS, 25, 5, DailyDivisorMethod.BY_25),
        (UnpaidDayMethod.FIXED_DAYS, 24, 5, DailyDivisorMethod.BY_26),
        (UnpaidDayMethod.WEEK_HOURS, 167, 5, DailyDivisorMethod.BY_22),
        (UnpaidDayMethod.ANNUAL_WEEK_DAYS, 1, 6, DailyDivisorMethod.BY_26),
    ],
)
def test_counting_convention(
    method: UnpaidDayMethod,
    divisor: int,
    days: int,
    expected: DailyDivisorMethod,
) -> None:
    """The counting convention is for the deduction and does not mutate the CCNL."""
    assert day_method(_clause(method, divisor), days) is expected


def test_role_exclusions_require_known_roles() -> None:
    """An excluded role or unknown cohort must not activate the clause."""
    clause = _clause(UnpaidDayMethod.HOURS, 173).model_copy(
        update={"excluded_roles": ("special",)}
    )
    rules = AbsenceRules(unpaid_day=(clause,))
    assert unpaid_day(_EVENT, rules, None) is None
    assert unpaid_day(_EVENT, rules, frozenset({"special"})) is None
    assert unpaid_day(_EVENT, rules, frozenset()) is clause


def test_required_role_selects_the_specific_clause() -> None:
    """The role-specific divisor is selected only when the role is stated."""
    ordinary = _clause(UnpaidDayMethod.HOURS, 170)
    night = _clause(UnpaidDayMethod.HOURS, 156).model_copy(
        update={"required_role": "night"}
    )
    rules = AbsenceRules(unpaid_day=(night, ordinary))
    assert unpaid_day(_EVENT, rules, None) is ordinary
    assert unpaid_day(_EVENT, rules, frozenset()) is ordinary
    assert unpaid_day(_EVENT, rules, frozenset({"other"})) is ordinary
    assert unpaid_day(_EVENT, rules, frozenset({"night"})) is night


def test_matches_required_and_excluded_roles() -> None:
    """Both cohort constraints must hold, and unknown roles prove neither."""
    general = _clause(UnpaidDayMethod.HOURS, 173)
    scoped = general.model_copy(
        update={"required_role": "shift", "excluded_roles": ("temporary",)}
    )
    assert _matches_roles(general, None)
    assert not _matches_roles(scoped, None)
    assert not _matches_roles(scoped, frozenset())
    assert _matches_roles(scoped, frozenset({"shift"}))
    assert not _matches_roles(scoped, frozenset({"shift", "temporary"}))


def test_month_hours_must_be_stated() -> None:
    """Do not infer the worker's scheduled paid hours from the calendar."""
    clause = _clause(UnpaidDayMethod.MONTH_HOURS, 175)
    terms = _terms(clause)
    assert day_units(_EVENT, terms, clause, _BASE) == Unstated(
        "AbsenceEvent.contract_month_hours", "contractual month hours are unknown"
    )
    with pytest.raises(InvalidInputError) as rejected:
        resolve_absence(_EVENT, terms)
    assert (rejected.value.field, rejected.value.feature) == (
        "AbsenceEvent.contract_month_hours",
        "absence",
    )
    assert "AbsenceEvent.hourly_rate" in (rejected.value.remediation or "")
    irregular = replace(_EVENT, contract_month_hours=Decimal(152))
    assert day_units(irregular, terms, clause, _BASE) == (
        Decimal(8),
        Decimal(26600),
        _BASE,
    )


def test_week_facts_must_be_stated() -> None:
    """Neither the days nor the hours of the week are supplied by a default."""
    clause = _clause(UnpaidDayMethod.WEEK_HOURS, 167)
    terms = _terms(clause)
    for field, adjusted in (
        ("full_time_week_days", replace(terms, full_time_week_days=None)),
        ("full_time_weekly_hours", replace(terms, full_time_weekly_hours=None)),
    ):
        missing = day_units(_EVENT, adjusted, clause, _BASE)
        assert isinstance(missing, Unstated)
        assert missing.field == f"Employment.{field}"
    six_days = replace(terms, full_time_week_days=6)
    quota = resolve_absence(_EVENT, six_days)
    assert quota.amount == Decimal("79.84")


@pytest.mark.parametrize(
    ("week_days", "divisor", "amount"), [(5, "21.5", "91.36"), (6, "26", "75.55")]
)
def test_annual_pay_uses_listed_earnings_and_completed_half_days(
    week_days: int, divisor: str, amount: str
) -> None:
    """Annual EUR 26,000 at 90.66%, divided by 12 and 21.5 or 26 days."""
    clause = _clause(UnpaidDayMethod.ANNUAL_WEEK_DAYS).model_copy(
        update={"multiplier": Decimal("0.9066")}
    )
    terms = replace(_terms(clause), full_time_week_days=week_days)
    missing = day_units(_EVENT, terms, clause, _BASE)
    assert isinstance(missing, Unstated)
    assert missing.field == "AbsenceEvent.listed_annual_pay"
    event = replace(_EVENT, listed_annual_pay=Decimal(26000))
    with localcontext(rounding=ROUND_UP):
        quota = resolve_absence(event, terms)
    assert (quota.divisor, quota.amount) == (Decimal(divisor), Decimal(amount))


def test_fixed_day_cannot_price_vertical_part_time() -> None:
    """The contractual daily fraction is not that of a vertical part timer."""
    clause = _clause(UnpaidDayMethod.FIXED_DAYS, 25)
    terms = replace(_terms(clause), part_time=True, vertical=True, month_chain=_CHAIN)
    with pytest.raises(MissingRuleError, match="vertical part time") as rejected:
        resolve_absence(_EVENT, terms)
    assert (rejected.value.as_of, rejected.value.feature) == (_DAY, "absence")
    assert "no_pay_due=True" in (rejected.value.remediation or "")


@pytest.mark.parametrize("excluded", [None, ()])
def test_whole_day_has_independent_rule_and_source(
    excluded: tuple[str, ...] | None,
) -> None:
    """Trace the clause, rate and units without replacing the shared daily rule."""
    clause = _clause(UnpaidDayMethod.HOURS, 173).model_copy(
        update={"base_excluded": excluded}
    )
    terms = _terms(clause)
    rules = applied_rules(_EVENT, terms)
    assert isinstance(rules, AbsenceRules)
    assert rules.daily_divisor_method is DailyDivisorMethod.BY_HOURLY
    quota = resolve_absence(_EVENT, terms)
    assert quota.amount == Decimal("92.49")
    decision = absence_decision(quota, terms, -quota.amount)
    assert decision.rule.endswith(".unpaid_day")
    assert decision.source == clause.provenance.location
    assert decision.inputs["unpaid_day_pay"] == _BASE
    assert decision.inputs["unpaid_day_multiplier"] == Decimal(1)
    assert decision.inputs["unpaid_day_method"] == "hours"
    assert decision.inputs["daily_divisor_method"] == "by_hourly"
    base_rule = decision.inputs["hourly_base_rule"]
    assert base_rule == terms.rule_of(
        "work_rules.time_supplements.hourly_base_method"
        if excluded is None
        else "work_rules.absence_rules.unpaid_day.base_excluded"
    )


@pytest.mark.parametrize(
    ("method", "convention", "divisor", "units", "amount"),
    [
        (UnpaidDayMethod.HOURS, DailyDivisorMethod.BY_HOURLY, 160, 16, 200),
        (UnpaidDayMethod.WEEK_HOURS, DailyDivisorMethod.BY_22, 25, 2, 80),
    ],
)
def test_role_clause_selects_its_own_pay_and_count(
    method: UnpaidDayMethod,
    convention: DailyDivisorMethod,
    divisor: int,
    units: int,
    amount: int,
) -> None:
    """Sixteen hours of the hourly base, or two days of the part-time month."""
    clause = _clause(
        method, 160 if method is UnpaidDayMethod.HOURS else 200
    ).model_copy(update={"required_role": "night", "base_excluded": ("seniority",)})
    terms = replace(
        _terms(clause),
        roles=frozenset({"night"}),
        part_time=True,
        chain=replace(_CHAIN, seniority=Decimal(100)),
        month_chain=MonthlyPayChain(Decimal(1000), Decimal(50), ()),
    )
    event = replace(
        _EVENT, hours=Decimal(16), end_date=date(2026, 3, 11), working_days=2
    )
    rules = applied_rules(event, terms)
    assert isinstance(rules, AbsenceRules)
    assert rules.daily_hours == Decimal(8)
    quota = resolve_absence(event, terms)
    assert quota.method is convention
    assert (quota.divisor, quota.units, quota.amount) == (
        Decimal(divisor),
        Decimal(units),
        Decimal(amount),
    )


def test_required_basis_must_be_positive() -> None:
    """Neither the contractual month hours nor the annual pay may be zero."""
    with pytest.raises(InvalidInputError, match="contract_month_hours"):
        replace(_EVENT, contract_month_hours=Decimal(0))
    with pytest.raises(InvalidInputError, match="listed_annual_pay"):
        replace(_EVENT, listed_annual_pay=Decimal(0))


def test_contract_hours_only_cover_one_calendar_month() -> None:
    """Never reuse a month's hours for a different payroll month."""
    with pytest.raises(InvalidInputError, match="contractual hours separately"):
        replace(_EVENT, end_date=date(2027, 3, 10), contract_month_hours=Decimal(176))
    same_month = replace(
        _EVENT, end_date=date(2026, 3, 11), contract_month_hours=Decimal(176)
    )
    assert same_month.contract_month_hours == Decimal(176)
