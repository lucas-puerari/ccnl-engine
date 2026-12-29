"""The fixed term that joins FAST on request, and the months it bears.

Turismo art. 163 c. 3 (ipotesi 5 luglio 2024, p. 47): a fixed term of an
initial term over three months joins on a written request and bears the
whole charge of the months of the year not worked.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.fund.health.fixed_term.rules import (
    idle_months,
    idle_year_notice,
    opted_in_fixed_term,
)
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund

_START = date(2026, 6, 1)


def _fund(code: str = "fast") -> ContractualFund:
    funds = load_ccnl("turismo-federalberghi").parameters.health_funds
    return next(f for f in funds if f.code == code)


def _period(end: date | None = None) -> EmploymentPeriod:
    return EmploymentPeriod(_START, end)


def test_a_fund_without_the_clause_enrols_no_fixed_term() -> None:
    """Fondo Est-like funds without the clause: never on request."""
    fund = _fund().model_copy(update={"fixed_term_opt_in": None})
    assert not opted_in_fixed_term(fund, FixedTerm(), _period(), frozenset({"fast"}))


def test_a_permanent_worker_is_not_a_fixed_term_on_request() -> None:
    """The clause is the fixed term's."""
    assert not opted_in_fixed_term(_fund(), Permanent(), _period(), frozenset({"fast"}))


@pytest.mark.parametrize("opt_ins", [None, frozenset(), frozenset({"ebnt"})])
def test_without_the_request_the_fixed_term_stays_out(
    opt_ins: frozenset[str] | None,
) -> None:
    """No written request naming the fund: no enrolment."""
    assert not opted_in_fixed_term(_fund(), FixedTerm(), _period(), opt_ins)


@pytest.mark.parametrize(
    ("contract", "period", "joined"),
    [
        (FixedTerm(), None, True),
        (FixedTerm(), _period(), True),
        (FixedTerm(), _period(date(2026, 9, 30)), True),
        (FixedTerm(), _period(date(2026, 8, 31)), False),
        (FixedTerm(term_ends_on=date(2026, 8, 31)), _period(), False),
        (FixedTerm(term_ends_on=date(2026, 9, 1)), _period(), True),
        (FixedTerm(term_ends_on=date(2026, 9, 1)), _period(date(2026, 8, 1)), True),
    ],
    ids=[
        "no-period",
        "open-end",
        "four-months",
        "three-months",
        "agreed-three-months",
        "agreed-over-three",
        "agreed-term-wins",
    ],
)
def test_only_an_initial_term_over_three_months_joins(
    contract: FixedTerm, period: EmploymentPeriod | None, joined: bool
) -> None:
    """The agreed term first, else the stated end; unknown joins."""
    opt_ins = frozenset({"fast"})
    assert opted_in_fixed_term(_fund(), contract, period, opt_ins) is joined


def _ctx(contract: object, end: date | None, month: date) -> SimpleNamespace:
    request = SimpleNamespace(contract_type=contract, employment_period=_period(end))
    contract_ctx = SimpleNamespace(tctx=SimpleNamespace(competence=month))
    return SimpleNamespace(request=request, contract=contract_ctx)


@pytest.mark.parametrize(
    ("end", "month", "months"),
    [
        (date(2026, 9, 30), date(2026, 9, 1), Decimal(3)),
        (date(2026, 12, 31), date(2026, 12, 1), Decimal(0)),
        (date(2027, 1, 31), date(2027, 1, 1), Decimal(11)),
        (date(2026, 9, 30), date(2026, 8, 1), Decimal(0)),
        (date(2027, 9, 30), date(2026, 9, 1), Decimal(0)),
        (None, date(2026, 9, 1), Decimal(0)),
    ],
    ids=["september", "december", "january", "before-end", "other-year", "no-end"],
)
def test_the_fixed_term_bears_the_months_after_the_end(
    end: date | None, month: date, months: Decimal
) -> None:
    """The months from the one after the end to December, in the end's run."""
    ctx = _ctx(FixedTerm(), end, month)
    assert idle_months(_fund(), ctx) == months  # type: ignore[arg-type]


def test_a_permanent_worker_bears_no_idle_months() -> None:
    """Only the fixed term on request bears them."""
    ctx = _ctx(Permanent(), date(2026, 9, 30), date(2026, 9, 1))
    assert idle_months(_fund(), ctx) == 0  # type: ignore[arg-type]


def test_no_idle_months_without_the_charge_or_the_period() -> None:
    """A clause that does not charge them, or an unknown period: none."""
    fund = _fund()
    rule = fund.fixed_term_opt_in
    assert rule is not None
    free = fund.model_copy(
        update={
            "fixed_term_opt_in": rule.model_copy(update={"idle_months_charged": False})
        }
    )
    ctx = _ctx(FixedTerm(), date(2026, 9, 30), date(2026, 9, 1))
    assert idle_months(free, ctx) == 0  # type: ignore[arg-type]
    assert idle_months(fund.model_copy(update={"fixed_term_opt_in": None}), ctx) == 0  # type: ignore[arg-type]
    ctx.request.employment_period = None
    assert idle_months(fund, ctx) == 0  # type: ignore[arg-type]


def test_the_run_of_the_end_says_which_year_it_counts() -> None:
    """An end in December too: no month left here, some in a year to June."""
    ctx = _ctx(FixedTerm(), date(2026, 12, 31), date(2026, 12, 1))
    funds = (_fund(), _fund("ebnt"), _fund().model_copy(update={"code": "other"}))
    assert idle_year_notice(funds, ctx) == (  # type: ignore[arg-type]
        CalculationIssue(
            code="fund_idle_months_calendar_year",
            message=(
                "the worker bears the contribution of fast, other for the months of "
                "the year not worked: the amount shown counts the months from the "
                "end to December; ask the fund whether its own year ends in another "
                "month"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability="contractual_funds",
            blocks=False,
        ),
    )


def test_no_word_on_the_year_before_the_end() -> None:
    """The month before the end withholds nothing for the months left."""
    ctx = _ctx(FixedTerm(), date(2026, 9, 30), date(2026, 8, 1))
    assert idle_year_notice((_fund(),), ctx) == ()  # type: ignore[arg-type]


def test_the_clause_of_turismo() -> None:
    """Over three months, the idle months charged, the apprentices counted."""
    fund = _fund()
    assert fund.fixed_term_opt_in is not None
    assert fund.fixed_term_opt_in.initial_months_over == 3
    assert fund.fixed_term_opt_in.idle_months_charged is True
    assert fund.apprentices_permanent is True
