"""The notices of the health funds the run pays by default, named or not.

A fund ``default_paid`` is posted when the employer states no funds, with a
provisional notice that does not block the run.  A fund ``on_statement`` is
posted only when named, with a notice whose rate hint is given only when the
fund has no rate of the CCNL.  A fund of named provinces is not posted when
the work province is unstated.  A month not worked with a worker's share
leaves a notice that does not block the run.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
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
from italian_payroll_engine.fund.health.fixed_term.rules import IDLE_YEAR
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    WorkPattern,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_COMMERCIO = "commercio-confcommercio"
_EDILIZIA = "edilizia-cooperative-ancpl"
_TURISMO = "turismo-federalberghi"


def _listed(ccnl: str, code: str) -> ContractualFund:
    """Find the named fund in the agreement.

    Returns:
        The fund with its original terms.
    """
    return next(f for f in load_ccnl(ccnl).parameters.health_funds if f.code == code)


def _request(
    ccnl: str,
    level: str,
    *,
    stated: frozenset[str] | None = None,
    province: str | None = None,
) -> PeriodCalculationRequest:
    """State the employer's fund choice for a regular March run.

    Returns:
        The period request with the given work province, if known.
    """
    return PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 31),
        ccnl_id=ccnl,
        level_code=level,
        employer=EmployerProfile(Headcount(20), contractual_funds=stated),
        pension_fund=NoPensionFund(),
        run=PayrollRun.regular(2026, 3),
        work_province=province,
    )


def _build(request: PeriodCalculationRequest) -> RunContext:
    """Resolve the contract, competence and proration for the request.

    Returns:
        The context without calculating a payslip.
    """
    return build_context(request, bundled_repository(), bundled_policies())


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


def test_unknown_issue_blocks_the_fund_capability_and_names_each_choice() -> None:
    """An unstated choice leaves the fund amounts incomplete and blocks the run."""
    funds = load_ccnl(_COMMERCIO).parameters.health_funds
    selected = tuple(f for f in funds if f.code in {"ebt", "fondo_est"})
    issue = unknown_issue(selected)
    assert issue.code == "contractual_funds_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.capability == "contractual_funds"
    assert issue.fact == "contractual_funds"
    assert issue.cause is IssueCause.FACT
    assert issue.blocks is True
    assert "the CCNL owes the funds ebt, fondo_est for this worker" in issue.message


@pytest.mark.parametrize(
    ("levels", "provinces", "months", "stated", "told"),
    [
        pytest.param(None, None, (), None, True, id="all"),
        pytest.param(("Q",), None, (), None, True, id="level"),
        pytest.param(("4",), None, (), None, False, id="other-level"),
        pytest.param(("Q",), ("IT-MI",), (), None, True, id="both"),
        pytest.param(("Q",), ("IT-RM",), (), None, False, id="other-province"),
        pytest.param(("4",), ("IT-MI",), (), None, False, id="province-only"),
        pytest.param(("Q",), ("IT-MI",), (3,), None, True, id="due-in-march"),
        pytest.param(("Q",), ("IT-MI",), (4,), None, False, id="due-in-april"),
        pytest.param(("Q",), ("IT-MI",), (3,), frozenset(), False, id="declined"),
    ],
)
def test_only_a_due_fund_that_covers_the_worker_prompts_for_a_statement(
    levels: tuple[str, ...] | None,
    provinces: tuple[str, ...] | None,
    months: tuple[int, ...],
    stated: frozenset[str] | None,
    told: bool,
) -> None:
    """In March, a level Q worker in Milano is told only about a due fund."""
    ctx = _build(_request(_COMMERCIO, "Q", province="IT-MI", stated=stated))
    base = _listed(_COMMERCIO, "ascom_covelco")
    fund = ContractualFund.model_validate(
        base.model_dump()
        | {"levels": levels, "provinces": provinces, "charged_in_months": months}
    )
    ccnl = ctx.contract.ccnl
    parameters = ccnl.parameters.model_copy(update={"health_funds": (fund,)})
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": parameters})
        ),
    )

    notices = fund_notices(ctx, (), stated, ())

    assert tuple(n.code for n in notices) == ((ON_STATEMENT,) if told else ())
    if told:
        (issue,) = notices
        assert issue.fact == "contractual_funds"
        assert issue.cause is IssueCause.FACT


def test_a_stated_default_fund_does_not_prompt_in_the_run() -> None:
    """An employer that names the national quota is not relying on the default."""
    stated = frozenset({"quota_nazionale"})
    ctx = _build(_request(_EDILIZIA, "2", stated=stated))
    quota = _listed(_EDILIZIA, "quota_nazionale")

    assert BY_DEFAULT not in {n.code for n in fund_notices(ctx, (quota,), stated, ())}


def test_the_run_uses_the_work_province_to_decide_the_province_notice() -> None:
    """Lazio is known, so the Sanimpresa notice must not ask for it."""
    ctx = _build(_request(_COMMERCIO, "4", province="IT-RM"))
    sanimpresa = _listed(_COMMERCIO, "sanimpresa")

    assert PROVINCE_UNSTATED not in {
        n.code for n in fund_notices(ctx, (sanimpresa,), None, ())
    }


def test_a_month_outside_the_work_pattern_prompts_about_the_worker_share() -> None:
    """March is not worked: Fondo Est has a worker share but no pay to use."""
    request = replace(
        _request(_COMMERCIO, "4"), work_pattern=WorkPattern(months=frozenset({4}))
    )
    ctx = _build(request)
    fondo_est = _listed(_COMMERCIO, "fondo_est")

    assert IDLE_SHARE in {n.code for n in fund_notices(ctx, (fondo_est,), None, ())}


@pytest.mark.parametrize(
    ("stated", "told"),
    [
        pytest.param(frozenset({"fast"}), True, id="pays-fast"),
        pytest.param(frozenset({"ebnt"}), False, id="does-not-pay-fast"),
    ],
)
def test_only_fast_paid_by_the_employer_prompts_about_the_remaining_year(
    stated: frozenset[str], told: bool
) -> None:
    """Turismo art. 163: the fixed term ending in March may owe April to December."""
    end = date(2026, 3, 31)
    request = replace(
        _request(_TURISMO, "4", stated=stated),
        contract_type=FixedTerm(term_ends_on=end),
        employment_period=EmploymentPeriod(date(2025, 10, 1), end),
        fund_opt_ins=frozenset({"fast"}),
    )
    ctx = _build(request)
    funds = (_listed(_TURISMO, "fast"), _listed(_TURISMO, "ebnt"))

    assert (IDLE_YEAR in {n.code for n in fund_notices(ctx, funds, stated, ())}) is told
