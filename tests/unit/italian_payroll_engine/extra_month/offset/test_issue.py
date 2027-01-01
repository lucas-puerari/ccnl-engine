"""Art. 143 of Studi professionali: when the prior extra month is missing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.offset.services import (
    offset_fourteenth,
    offset_terms,
    prior_extra_issue,
    run_offset_issue,
    with_offset_issue,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("studi-professionali-confprofessioni")
_RULE = _CCNL.parameters.fourteenth_prior_extra_offset
assert _RULE is not None
_ENTRY = _RULE.entry_on
_ON_ENTRY = EmploymentPeriod(_ENTRY)
_AFTER = EmploymentPeriod(date.fromordinal(_ENTRY.toordinal() + 1))
_FOURTEENTH, _THIRTEENTH = ExtraMonthKind.FOURTEENTH, ExtraMonthKind.THIRTEENTH


def _context(
    kind: str = "regular",
    accrued: int | None = None,
    settled: tuple[tuple[ExtraMonthKind, int], ...] = (),
    amount: Decimal | None = None,
) -> RunContext:
    accrual = None if accrued is None else SimpleNamespace(accrued=Decimal(accrued))
    settlements = tuple(
        SimpleNamespace(kind=k, accrued=Decimal(months)) for k, months in settled
    )
    context = SimpleNamespace(
        payment=SimpleNamespace(run_id=SimpleNamespace(kind=kind)),
        accrual=accrual,
        settlements=settlements,
        contract=SimpleNamespace(ccnl=_CCNL),
        request=SimpleNamespace(
            employment_period=_ON_ENTRY, prior_extra_month_amount=amount
        ),
    )
    return cast("RunContext", context)


def test_the_day_of_entry_is_still_covered() -> None:
    """A worker hired on the entry day could have had the pay, one later not."""
    issue = prior_extra_issue(_RULE, _ON_ENTRY, None)

    assert issue is not None
    assert issue.fact == "prior_extra_month_amount"
    assert prior_extra_issue(_RULE, None, None) == issue
    assert prior_extra_issue(_RULE, _AFTER, None) is None
    assert prior_extra_issue(_RULE, _ON_ENTRY, Decimal(0)) is None
    assert prior_extra_issue(None, _ON_ENTRY, None) is None


@pytest.mark.parametrize(
    ("context", "flagged"),
    [
        (_context("fourteenth", 1), True),
        (_context("fourteenth", 0), False),
        (_context("fourteenth"), False),
        (_context("thirteenth", 1), False),
        (_context(settled=((_FOURTEENTH, 1),)), True),
        (_context(settled=((_FOURTEENTH, 0),)), False),
        (_context(settled=((_THIRTEENTH, 1),)), False),
        (_context(settled=((_THIRTEENTH, 1), (_FOURTEENTH, 1))), True),
        (_context("fourteenth", 1, amount=Decimal(5)), False),
    ],
    ids=[
        "paid",
        "nothing-accrued",
        "no-accrual",
        "thirteenth",
        "settled",
        "nothing-settled",
        "thirteenth-settled",
        "both-settled",
        "amount-stated",
    ],
)
def test_the_run_must_pay_a_fourteenth(context: RunContext, *, flagged: bool) -> None:
    """The amount is asked only when a fourteenth is paid or settled."""
    issue = prior_extra_issue(_RULE, _ON_ENTRY, None)

    assert run_offset_issue(context) == (issue if flagged else None)


def test_the_issue_joins_those_of_the_settlement() -> None:
    """Appended after the others; nothing changes without one."""
    issue = prior_extra_issue(_RULE, _ON_ENTRY, None)
    assert issue is not None
    base = ExtraMonthSettlement(inps_base=Decimal(7), issues=(issue,))

    flagged = with_offset_issue(base, _context("fourteenth", 1))

    assert flagged.issues == (issue, issue)
    assert flagged.inps_base == Decimal(7)
    assert with_offset_issue(base, _context()) is base


def test_the_terms_of_the_run() -> None:
    """The clause, the employment and the stated amount, in this order."""
    assert offset_terms(_context(amount=Decimal(5))) == (_RULE, _ON_ENTRY, Decimal(5))


@pytest.mark.parametrize(
    ("employment", "amount", "left"),
    [
        (_ON_ENTRY, "1", "99.00"),
        (None, "1", "99.00"),
        (_AFTER, "1", "100"),
        (_ON_ENTRY, "0", "100"),
        (_ON_ENTRY, "0.018", "99.98"),
    ],
    ids=["on-entry", "undated", "after", "zero", "rounded"],
)
def test_the_credit_is_taken_off_to_the_cent(
    employment: EmploymentPeriod | None, amount: str, left: str
) -> None:
    """The whole credit of a worker who could have received it."""
    chain = MonthlyPayChain(base=Decimal(100), seniority=Decimal(0), allowances=())

    result = offset_fourteenth(chain, _RULE, employment, Decimal(amount), Decimal(1))

    assert result.base == Decimal(left)


def test_the_credit_goes_over_the_allowances_in_order() -> None:
    """135 against 100 + 20 + 10 + 10 leaves 5 of the last allowance."""
    allowance = _CCNL.level_by_code("1").fixed_allowances[0]
    chain = MonthlyPayChain(
        base=Decimal(100),
        seniority=Decimal(20),
        allowances=((allowance, Decimal(10)), (allowance, Decimal(10))),
    )

    result = offset_fourteenth(chain, _RULE, _ON_ENTRY, Decimal(135), Decimal(1))

    assert (result.base, result.seniority) == (Decimal(0), Decimal(0))
    assert result.allowances == ((allowance, Decimal(0)), (allowance, Decimal(5)))
