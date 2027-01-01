"""Direct cases for selecting, pricing and reporting declared daily quotas."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.day.results import (
    DECLARED_DAILY_QUOTA,
    declared_day_notices,
)
from italian_payroll_engine.absence.decision.rules import _rule_cited, absence_decision
from italian_payroll_engine.absence.models import (
    AbsenceRules,
    DailyDivisorMethod,
    UnpaidDay,
    UnpaidDayMethod,
)
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.month.services import priced_absence
from italian_payroll_engine.absence.policies import (
    RULE_PATH,
    _declared_base,
    applied_rules,
    day_base,
    declared_day_rules,
    resolve_absence,
)
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.event.total.handlers import _EventAccumulator
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

_EVENT = AbsenceEvent(date(2026, 3, 13), Decimal(8), working_days=1)
_CHAIN = MonthlyPayChain(Decimal(2400), Decimal(0), ())
_CCNL = load_ccnl("commercio-confcommercio")
assert _CCNL.work_rules is not None
_WORK = _CCNL.work_rules
assert _WORK.absence_rules is not None
_VERIFIED = _WORK.absence_rules.provenance
assert _VERIFIED is not None
_DERIVED = _VERIFIED.model_copy(update={"status": ProvenanceStatus.DERIVED})
_RULE = AbsenceRules(
    daily_divisor_method=DailyDivisorMethod.BY_30,
    provenance=_DERIVED,
    declared_reading=True,
)
_CLAUSE = UnpaidDay(
    method=UnpaidDayMethod.FIXED_DAYS, divisor=Decimal(25), provenance=_VERIFIED
)


def _terms(rules: AbsenceRules | None = _RULE) -> HourlyTerms:
    """Build terms with a fixed monthly basis.

    Returns:
        Hourly terms with the requested absence rule.
    """
    return HourlyTerms(
        ccnl=_CCNL.model_copy(
            update={"work_rules": _WORK.model_copy(update={"absence_rules": rules})}
        ),
        chain=_CHAIN,
        full_time_week_days=5,
        full_time_weekly_hours=Decimal(40),
    )


@pytest.mark.parametrize(
    "rules",
    [
        None,
        AbsenceRules(
            daily_divisor_method=DailyDivisorMethod.BY_30, provenance=_DERIVED
        ),
        _RULE.model_copy(update={"daily_divisor_method": DailyDivisorMethod.BY_26}),
        _RULE.model_copy(update={"provenance": None}),
        _RULE.model_copy(update={"provenance": _VERIFIED}),
        _RULE.model_copy(update={"unpaid_day": (_CLAUSE,)}),
    ],
)
def test_only_derived_thirtieths_explicitly_enabled_and_without_clause(
    rules: AbsenceRules | None,
) -> None:
    """No declared quote for an unmarked, unproven, verified or superseded rule."""
    assert declared_day_rules(_EVENT, _terms(rules)) is None
    assert declared_day_notices(_EVENT, _terms(rules)) == ()


def test_selects_whole_days_without_promoting_provenance() -> None:
    """An hours-only event still follows the prior hourly path."""
    terms = _terms()
    hours = replace(_EVENT, working_days=None)
    assert declared_day_rules(hours, terms) is None
    hourly = applied_rules(hours, terms)
    assert isinstance(hourly, AbsenceRules)
    assert hourly.daily_divisor_method is DailyDivisorMethod.BY_HOURLY
    assert declared_day_rules(_EVENT, terms) is _RULE
    assert applied_rules(_EVENT, terms) is _RULE
    assert _RULE.provenance is _DERIVED


@pytest.mark.census("assicurazioni-ania")
def test_separate_declared_thirtieth_keeps_the_ordinary_rule() -> None:
    """The previous rejection becomes an EUR 80 deduction with a notice."""
    work = load_ccnl("assicurazioni-ania").work_rules
    assert work is not None
    rules = work.absence_rules
    assert rules is not None
    assert rules.daily_divisor_method is DailyDivisorMethod.BY_26
    assert rules.declared_day_provenance is not None
    terms = _terms(rules)
    quota = resolve_absence(_EVENT, terms)
    assert quota.amount == Decimal(80)
    assert declared_day_notices(_EVENT, terms) == (DECLARED_DAILY_QUOTA,)
    assert _rule_cited(quota, terms) == (
        f"{RULE_PATH}.declared_day_provenance",
        rules.declared_day_provenance.location,
    )


def test_independent_clause_still_prices_the_day() -> None:
    """EUR 2,400 / 25 is EUR 96, not the declared EUR 80."""
    terms = _terms(_RULE.model_copy(update={"unpaid_day": (_CLAUSE,)}))
    actual = applied_rules(_EVENT, terms)
    assert isinstance(actual, AbsenceRules)
    assert actual.daily_divisor_method is DailyDivisorMethod.BY_25
    quota = resolve_absence(_EVENT, terms)
    assert quota.amount == Decimal(96)
    assert quota.day_clause == (_CLAUSE, _CHAIN.base)
    assert (
        absence_decision(quota, terms, -quota.amount).inputs["hourly_base_monthly"]
        == _CHAIN.base
    )


def test_monthly_cash_base_excludes_non_cash_and_named_exclusions() -> None:
    """The worked-day pay basis is separate from the hourly wage."""

    def allowance(code: str, **flags: bool) -> tuple[Allowance, Decimal]:
        """Build a monthly allowance with the given flags.

        Returns:
            The allowance and its monthly value of EUR 30.
        """
        return Allowance.model_validate({
            "code": code,
            "description": code,
            "monthly": {
                "periods": [
                    {"valid_from": "2026-01-01", "valid_until": None, "value": "30"}
                ]
            },
            **flags,
        }), Decimal(30)

    chain = replace(
        _CHAIN,
        seniority=Decimal(60),
        allowances=(
            allowance("paid"),
            allowance("named"),
            allowance("in_kind", in_kind=True),
            allowance("irrelevant", absence_relevant=False),
        ),
    )
    terms = replace(_terms(), chain=chain)
    assert day_base(_EVENT, terms, _RULE).monthly == Decimal(2520)
    excluded = _RULE.model_copy(update={"base_excluded": ("seniority", "named")})
    event = replace(
        _EVENT, hours=Decimal(16), end_date=date(2026, 3, 14), working_days=2
    )
    base = _declared_base(event, terms, excluded)
    assert base.monthly == Decimal(2430)
    assert base.components == (("base_salary", Decimal(2400)), ("paid", Decimal(30)))
    assert base.divisor == Decimal(240)
    assert base.rate == Decimal("10.125")
    assert base.method is HourlyBaseMethod.GROSS_INCL_ALLOWANCES


def test_prices_and_cites_a_declared_daily_base() -> None:
    """The effective hourly rate is merely a way to post the daily deduction."""
    terms = _terms()
    quota = resolve_absence(_EVENT, terms)
    assert quota.amount == Decimal(80)
    assert quota.declared_reading
    assert _rule_cited(quota, terms) == (RULE_PATH, _DERIVED.location)
    paid, (decision,), notices = priced_absence(_EVENT, terms)
    assert paid.hourly_rate == Decimal(10)
    assert decision.amount == Decimal(-80)
    assert decision.inputs["declared_daily_base"] == Decimal(2400)
    assert "hourly_base_rule" not in decision.inputs
    assert notices == declared_day_notices(_EVENT, terms) == (DECLARED_DAILY_QUOTA,)


def test_whole_month_and_explicit_rate_do_not_read_the_quota() -> None:
    """No notice for amounts settled without dividing monthly pay."""
    terms = _terms()
    found = MonthDeduction(Decimal(2400), True, Decimal(2400), 0)
    settled = replace(terms, deduction=found)
    assert declared_day_notices(_EVENT, settled) == ()
    paid, (decision,), notices = priced_absence(_EVENT, settled)
    assert paid.hourly_rate == Decimal(300)
    assert decision.amount == Decimal(-2400)
    assert notices == ()
    manual = replace(_EVENT, hourly_rate=Decimal(12))
    assert priced_absence(manual, terms) == (manual, (), ())
    with pytest.raises(MissingRuleError, match="status derived"):
        priced_absence(
            _EVENT, _terms(_RULE.model_copy(update={"declared_reading": False}))
        )


def test_accumulator_keeps_only_the_first_declared_notice() -> None:
    """Other repeated issues retain their previous behavior."""
    zero = Decimal(0)
    cap = RegimeCapAccount()
    acc = _EventAccumulator(zero, zero, cap, cap)
    other = CalculationIssue(
        code="other",
        message="Other",
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
    )
    for _ in range(2):
        acc.add(_EVENT, EventEffect(issues=[other, DECLARED_DAILY_QUOTA]))
    assert acc.issues == [other, DECLARED_DAILY_QUOTA, other]
