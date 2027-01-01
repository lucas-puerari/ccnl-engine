"""The notices of the health funds the run pays by default, named or not.

A fund ``default_paid`` is posted when the employer states no funds, with a
provisional notice that does not block the run.  A fund ``on_statement`` is
posted only when named, with a notice whose rate hint is given only when the
fund has no rate of the CCNL.  A fund of named provinces is not posted when
the work province is unstated.  A month not worked with a worker's share
leaves a notice that does not block the run.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.fund.health.default import policies
from italian_payroll_engine.fund.health.default.policies import (
    BY_DEFAULT,
    CAPABILITY,
    FACT,
    IDLE_SHARE,
    ON_STATEMENT,
    PROVINCE_UNSTATED,
    default_notice,
    fund_notices,
    idle_notice,
    province_notice,
    statement_notice,
    unknown_issue,
)

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext


def _fund(
    code: str,
    *,
    default_paid: bool = False,
    on_statement: bool = False,
    employee: Decimal | None = None,
    employer: object | None = None,
    provinces: frozenset[str] | None = None,
) -> ContractualFund:
    """Build a fund with the attributes the notices read.

    Returns:
        The fund, with the flags, shares and rate given.
    """
    return cast(
        "ContractualFund",
        SimpleNamespace(
            code=code,
            default_paid=default_paid,
            on_statement=on_statement,
            employee=employee,
            employer=employer,
            provinces=provinces,
        ),
    )


def test_an_unstated_default_fund_is_noticed_without_blocking() -> None:
    """No funds stated, fund_a paid by default: one provisional notice, not blocking."""
    (issue,) = default_notice((_fund("fund_a", default_paid=True),), None)
    assert issue.code == BY_DEFAULT
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == CAPABILITY
    assert issue.fact == FACT
    assert issue.blocks is False
    assert "fund_a" in issue.message


def test_a_stated_choice_silences_the_default_notice() -> None:
    """Funds stated by the employer: no default notice."""
    funds = (_fund("fund_a", default_paid=True),)
    assert default_notice(funds, frozenset({"fund_a"})) == ()


def test_the_idle_month_notice_names_the_fixed_shares_and_blocks_nothing() -> None:
    """Month not worked, fund_a has a worker share: one notice, provisional."""
    funds = (_fund("fund_a", employee=Decimal(2)), _fund("fund_b"))
    (issue,) = idle_notice(funds, True)
    assert issue.code == IDLE_SHARE
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == CAPABILITY
    assert issue.blocks is False
    assert "fund_a" in issue.message
    assert "fund_b" not in issue.message


def test_a_worked_month_or_no_worker_share_has_no_idle_notice() -> None:
    """A month with pay, or funds with no worker share: nothing to notice."""
    assert idle_notice((_fund("fund_a", employee=Decimal(2)),), False) == ()
    assert idle_notice((_fund("fund_b"),), True) == ()


def test_an_unrated_on_statement_fund_is_noticed_with_the_rate_hint() -> None:
    """On-statement fund with no CCNL rate: notice, rate hint at the end."""
    funds = (_fund("fund_a", on_statement=True),)
    (issue,) = statement_notice(funds, None)
    assert issue.code == ON_STATEMENT
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == CAPABILITY
    assert issue.blocks is False
    assert issue.message.endswith("with its rate in EmployerProfile.fund_rates")


def test_a_rated_on_statement_fund_has_no_rate_hint() -> None:
    """On-statement fund with a rate of the CCNL: notice without the rate hint."""
    funds = (_fund("fund_a", on_statement=True, employer=SimpleNamespace(rate=None)),)
    (issue,) = statement_notice(funds, None)
    assert "EmployerProfile.fund_rates" not in issue.message


def test_a_named_on_statement_fund_has_no_notice() -> None:
    """Funds stated by the employer: no statement notice."""
    funds = (_fund("fund_a", on_statement=True),)
    assert statement_notice(funds, frozenset({"fund_a"})) == ()


def test_a_fund_of_named_provinces_is_noticed_when_the_province_is_unstated() -> None:
    """Fund for Milano, work province unstated: provisional notice on the fact."""
    funds = (_fund("fund_a", provinces=frozenset({"MI"})),)
    (issue,) = province_notice(funds, None)
    assert issue.code == PROVINCE_UNSTATED
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "work_province"
    assert issue.capability == CAPABILITY
    assert issue.blocks is False


def test_a_stated_province_or_an_on_statement_fund_has_no_province_notice() -> None:
    """Province stated, or a fund posted only when named: no province notice."""
    funds = (_fund("fund_a", provinces=frozenset({"MI"})),)
    assert province_notice(funds, "MI") == ()
    named = (_fund("fund_b", provinces=frozenset({"MI"}), on_statement=True),)
    assert province_notice(named, None) == ()


def test_the_solidarity_notice_reads_the_items_of_this_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The run id of the context reaches the solidarity notice with the items."""
    for name in (
        "default_notice",
        "statement_notice",
        "idle_notice",
        "first_enrolment_notice",
        "first_year_notice",
        "idle_year_notice",
        "arrears_notice",
        "association_notice",
        "province_notice",
    ):
        monkeypatch.setattr(policies, name, Mock(return_value=()))
    solidarity = Mock(return_value=())
    monkeypatch.setattr(policies, "solidarity_notice", solidarity)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(parameters=SimpleNamespace(health_funds=())),
                level=SimpleNamespace(code="D1"),
                tctx=SimpleNamespace(competence=date(2026, 3, 31)),
            ),
            request=SimpleNamespace(
                work_province=None, employer=SimpleNamespace(options={})
            ),
            proration=SimpleNamespace(idle=False),
            run_id="run-1",
        ),
    )
    items = ()
    assert fund_notices(ctx, (), None, items) == ()
    solidarity.assert_called_once_with((), items, "run-1")


def test_default_notice_separates_the_fund_names() -> None:
    """The notice lists the funds paid by default with a comma separator."""
    funds = load_ccnl("edilizia-cooperative-ancpl").parameters.health_funds
    selected = tuple(f for f in funds if f.code in {"sanedil", "quota_nazionale"})
    unique = (selected[0], next(f for f in selected if f.code == "quota_nazionale"))
    (issue,) = default_notice(unique, None)
    assert "the funds sanedil, quota_nazionale are paid by default" in issue.message


def test_statement_notice_separates_the_fund_names() -> None:
    """The notice lists both funds that require a statement."""
    funds = load_ccnl("turismo-federalberghi").parameters.health_funds
    selected = tuple(f for f in funds if f.code in {"covelco", "quadrifor"})
    (issue,) = statement_notice(selected, None)
    assert "the CCNL provides for covelco, quadrifor and the measure" in issue.message


def test_rated_statement_notice_ends_without_a_rate_hint() -> None:
    """A fund with a CCNL rate needs no extra text after the naming instruction."""
    funds = load_ccnl("turismo-federalberghi").parameters.health_funds
    fund = next(f for f in funds if f.code == "covelco")
    (issue,) = statement_notice((fund,), None)
    assert issue.message.endswith(
        "EmployerProfile.contractual_funds if the employer pays it"
    )


def test_province_notice_separates_the_fund_names() -> None:
    """Both provincial funds are named, separated by a comma."""
    funds = load_ccnl("commercio-confcommercio").parameters.health_funds
    fund = next(f for f in funds if f.code == "sanimpresa")
    other = type(fund).model_validate(fund.model_dump() | {"code": "other"})
    (issue,) = province_notice((fund, other), None)
    assert (
        "the funds sanimpresa, other are owed only in some provinces" in issue.message
    )


def test_idle_notice_explains_the_employer_and_worker_shares() -> None:
    """The idle-month notice explains the shares and names both funds."""
    funds = load_ccnl("commercio-confcommercio").parameters.health_funds
    selected = tuple(f for f in funds if f.code in {"ebt", "fondo_est"})
    (issue,) = idle_notice(selected, True)
    assert issue.message.startswith(
        "the month has no pay: the employer owes its fixed share of "
        "the funds ebt, fondo_est it pays, and the share of the worker is not withheld."
    )


def test_unknown_issue_names_each_fund() -> None:
    """The missing-fact issue names the funds the employer must choose."""
    funds = load_ccnl("commercio-confcommercio").parameters.health_funds
    selected = tuple(f for f in funds if f.code in {"ebt", "fondo_est"})
    issue = unknown_issue(selected)
    assert "the CCNL owes the funds ebt, fondo_est for this worker" in issue.message
