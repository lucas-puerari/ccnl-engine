"""The injury of a florovivaista on the contractual wage of 1 February.

Area 2: 8.09 x 169 = 1,367.21 a month, with three increments 1,401.29, 53.90 a day;
from 1 June 2026 8.50259 x 169 = 1,436.94.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.reference.rules import (
    WAGE_UNKNOWN,
    insurer_basis_issues,
    on_february_wage,
    on_prior_net_pay,
    paid_by_fund,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
    FLOWERS,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules

D = Decimal
_YEAR = 2026
_EVENT = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31))


def _rules() -> InjuryRules:
    work = load_ccnl(AGRI).work_rules
    assert work is not None
    rules = work.subsector_rules[FLOWERS].injury_rules
    assert rules is not None
    return rules


def _conventional_rules() -> InjuryRules:
    work = load_ccnl("cooperative-consorzi-agricoli").work_rules
    assert work is not None
    return work.fixed_term_injury_rules_by_role["operaio_agricolo"]


def _firm(member: bool | None) -> EmployerProfile:
    return EmployerProfile(headcount=Headcount(10), extra_legem_fund_member=member)


def _pay(base: str, seniority: str = "0", firm: str = "0") -> MonthPay:
    forever = {"valid_from": "2025-01-01", "valid_until": None, "value": "0"}
    own = Allowance.model_validate({
        "code": "OWN",
        "description": "Of the firm",
        "monthly": {"periods": [forever]},
    })
    return MonthPay(
        chain=MonthlyPayChain(D(base), D(seniority), ((own, D(firm)),)),
        quota=DailyQuota(DailyDivisorMethod.BY_26, D(26)),
        extra_months=2,
        employee_rate=D(0),
    )


def _terms(
    february: str | None, pay: MonthPay | None, part_time: Decimal | None = None
) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=pay,
        rates=bundled_repository().load_insured_absence_rates(),
        rules=None,
        hourly_divisor=D(169),
        weekly_hours=D(39),
        permanent=True,
        apprentice=False,
        rule="r",
        rule_version="1",
        part_time=part_time,
        february_pay=None if february is None else D(february),
    )


def _rates(rules: InjuryRules | None) -> list[Decimal]:
    assert rules is not None
    return [b.rate for b in rules.integration_bands]


def test_the_bands_are_the_share_of_the_wage_of_february() -> None:
    """1,300 / 26 = 50 of the 65 a day the month pays."""
    terms = _terms("1300", _pay("1430", "260"))
    rules, issues = on_february_wage(_rules(), terms, _EVENT, _YEAR)
    assert (_rates(rules), issues) == ([D(50) * 26 / D(1690), D(0)], ())


def test_the_wage_of_a_part_time_worker() -> None:
    """Half of the 50 a day; a whole wage the event states is not cut again."""
    terms = _terms("1300", _pay("650"), D("0.5"))
    rules, _ = on_february_wage(_rules(), terms, _EVENT, _YEAR)
    assert _rates(rules) == [D(1), D(0)]
    stated = replace(_EVENT, contractual_wage_by_year={_YEAR: D("12.5")})
    rules, _ = on_february_wage(_rules(), terms, stated, _YEAR)
    assert _rates(rules) == [D("0.5"), D(0)]


def test_the_wage_the_event_states_for_the_year() -> None:
    """The one of another year is not read."""
    terms = _terms("1300", _pay("1300"))
    stated = replace(_EVENT, contractual_wage_by_year={_YEAR: D(40), 2027: D(45)})
    for year, rate in ((_YEAR, D("0.8")), (2027, D("0.9")), (2028, D(1))):
        rules, issues = on_february_wage(_rules(), terms, stated, year)
        assert (_rates(rules), issues) == ([rate, D(0)], ())


def test_a_wage_per_insured_day_is_read_as_a_daily_amount() -> None:
    """1,300 / 26 = 50 for each day the INAIL pays; the bands stay as written."""
    rule = _rules().model_copy(update={"reference_wage_per_insured_day": True})
    terms = _terms("1300", _pay("1430", "260"))
    rules, issues = on_february_wage(rule, terms, _EVENT, _YEAR)
    assert rules is not None
    assert (rules.reference_daily_wage, issues) == (D(50), ())
    assert rules.integration_bands == rule.integration_bands


def test_a_wage_not_known_is_that_of_the_month() -> None:
    """The contractual pay of the run, without the firm's, and it is asked for."""
    terms = _terms(None, _pay("1170", "130", firm="130"))
    rules, (issue,) = on_february_wage(_rules(), terms, _EVENT, _YEAR)
    assert _rates(rules) == [D(50) * 26 / D(1430), D(0)]
    assert issue.code == WAGE_UNKNOWN == "injury_reference_wage_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == "workplace_injury"
    assert (issue.cause, issue.fact) == (IssueCause.FACT, "contractual_wage_by_year")
    assert issue.message == (
        "the CCNL tops the injury up to the contractual daily wage of 1 February of "
        "the year: state WorkInjuryEvent.contractual_wage_by_year, with the "
        "increments, or the provincial element in force on that day; the wage of the "
        "month is used meanwhile"
    )


@pytest.mark.parametrize("stated", [False, True])
def test_historical_net_pay_is_compared_to_all_current_pay(*, stated: bool) -> None:
    """EUR 1200 net is EUR 1500 gross, or 75% of EUR 1800 + 200."""
    rule = _rules().model_copy(update={"prior_net_pay": True, "integration_rate": D(1)})
    pay = replace(_pay("1800"), agreed_share=D(200), employee_rate=D("0.2"))
    event = replace(_EVENT, prior_average_net_monthly_pay=D(1200) if stated else None)
    found, issues = on_prior_net_pay(rule, pay, event)
    if stated:
        assert found is not None
        assert found.integration_rate == found.carenza_rate == D("0.75")
        assert not issues
    else:
        assert found is rule
        (issue,) = issues
        assert (
            issue.code,
            issue.capability,
            issue.status,
            issue.cause,
            issue.blocks,
        ) == (
            "injury_prior_net_pay_fallback",
            "workplace_injury",
            CalculationStatus.FINAL,
            IssueCause.CONDITION,
            False,
        )
        assert issue.message == (
            "Historical net pay could not be used. The injury target "
            "uses current ordinary pay; state "
            "WorkInjuryEvent.prior_average_net_monthly_pay when available."
        )


def test_the_wage_is_not_asked_for_without_a_top_up() -> None:
    """The law alone needs none."""
    law = _rules().model_copy(update={"integration_bands": ()})
    rules, issues = on_february_wage(law, _terms(None, _pay("1300")), _EVENT, _YEAR)
    assert (_rates(rules), issues) == ([], ())


def test_what_the_clause_does_not_touch() -> None:
    """No rules, a top-up on the pay of the month, no monthly pay."""
    terms = _terms("1300", _pay("1430"))
    apart = _rules().model_copy(update={"february_wage": False})
    assert on_february_wage(None, terms, _EVENT, _YEAR) == (None, ())
    assert on_february_wage(apart, terms, _EVENT, _YEAR) == (apart, ())
    for pay in (None, _pay("0")):
        same = on_february_wage(_rules(), _terms("1300", pay), _EVENT, _YEAR)
        assert same == (_rules(), ())


@pytest.mark.parametrize(
    ("employer", "february", "paid"),
    [
        (None, True, False),
        (_firm(None), True, False),
        (_firm(member=False), True, False),
        (_firm(member=True), True, True),
        (_firm(member=True), False, False),
    ],
    ids=["no-employer", "not-stated", "no-member", "member", "another-ccnl"],
)
def test_a_cassa_pays_the_top_up_of_its_members(
    employer: EmployerProfile | None, *, february: bool, paid: bool
) -> None:
    """Only where the clause of art. 62 names it."""
    rules = _rules().model_copy(update={"february_wage": february})
    terms = replace(_terms("1300", _pay("1300")), employer=employer)
    assert paid_by_fund(rules, terms) is paid


def test_a_conventional_wage_without_a_top_up_asks_for_nothing() -> None:
    """With no band to price, neither the fund nor the wage is needed."""
    law = _conventional_rules().model_copy(update={"integration_bands": ()})
    terms = replace(_terms(None, _pay("1300")), permanent=False)
    assert on_february_wage(law, terms, _EVENT, _YEAR) == (law, ())


def test_the_conventional_daily_wage_leaves_the_top_up_rate_unchanged() -> None:
    """Art. 63 targets 80% of the stated EUR 40, not of EUR 50 current pay."""
    terms = replace(
        _terms(None, _pay("1300")), permanent=False, employer=_firm(member=False)
    )
    event = replace(_EVENT, contractual_wage_by_year={_YEAR: D(40)})
    rules, issues = on_february_wage(_conventional_rules(), terms, event, _YEAR)
    assert rules is not None
    assert (rules.reference_daily_wage, _rates(rules), issues) == (
        D(40),
        [D("0.80")],
        (),
    )


@pytest.mark.parametrize(
    ("member", "wages", "fact", "message"),
    [
        (
            None,
            {_YEAR: D(40)},
            "extra_legem_fund_member",
            "State whether the employer belongs to the extra legem fund.",
        ),
        (
            False,
            {_YEAR - 1: D(40)},
            "contractual_wage_by_year",
            "State the ministerial conventional daily wage for the province and year.",
        ),
    ],
    ids=["membership-not-stated", "wage-not-stated-for-year"],
)
def test_a_missing_conventional_wage_fact_leaves_only_statutory_pay(
    member: bool | None, wages: dict[int, Decimal], fact: str, message: str
) -> None:
    """Neither ordinary pay nor another year's wage supplies a missing fact."""
    terms = replace(
        _terms("1300", _pay("1300")), permanent=False, employer=_firm(member)
    )
    event = replace(_EVENT, contractual_wage_by_year=wages)
    rules, (issue,) = on_february_wage(_conventional_rules(), terms, event, _YEAR)
    assert rules is not None
    assert rules.inail_indemnity
    assert rules.reference_daily_wage is None
    assert not rules.integration_bands
    assert (issue.code, issue.status, issue.capability, issue.cause, issue.fact) == (
        WAGE_UNKNOWN,
        CalculationStatus.PROVISIONAL,
        "workplace_injury",
        IssueCause.FACT,
        fact,
    )
    assert issue.message == message


@pytest.mark.parametrize(
    ("certified", "indemnity", "estimated"),
    [(None, D(32), True), (D(40), D(32), False), (None, D(0), False)],
    ids=["estimated-advance", "certified-basis", "no-advance"],
)
def test_only_an_estimated_net_insurer_payment_needs_a_certified_basis(
    certified: Decimal | None, indemnity: Decimal, *, estimated: bool
) -> None:
    """A positive ENPAIA advance without a certified basis is provisional."""
    work = load_ccnl("cooperative-consorzi-agricoli").work_rules
    assert work is not None
    rule = work.injury_rules_by_category[WorkerCategory.IMPIEGATO]
    event = replace(_EVENT, insurer_net_daily_pay=certified)
    issues = insurer_basis_issues(rule, event, indemnity)
    if not estimated:
        assert not issues
        return
    (issue,) = issues
    assert (issue.code, issue.status, issue.capability, issue.cause, issue.fact) == (
        "injury_insurer_net_basis_unknown",
        CalculationStatus.PROVISIONAL,
        "workplace_injury",
        IssueCause.FACT,
        "insurer_net_daily_pay",
    )
    assert issue.message == (
        "The injury advance uses estimated contribution-net current pay. "
        "State the certified net daily insurer base for the month of the injury, "
        "including extra-month twelfths."
    )
