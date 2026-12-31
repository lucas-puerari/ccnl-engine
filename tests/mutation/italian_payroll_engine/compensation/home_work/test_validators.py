"""The readings a run of a home worker says."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.home_work.policies import HomeWorkBasis
from italian_payroll_engine.compensation.home_work.validators import (
    EXPENSES_TAXED,
    FUND_ELEMENTS,
    home_work_issues,
)
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.commission.rules import with_commission

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("comunicazione-artigianato-confartigianato")
_TABLE = MonthlyPayChain(base=Decimal(1730), seniority=Decimal(0), allowances=())


def _found(basis: HourlyBasis | None, *elements: str) -> tuple[CalculationIssue, ...]:
    chain = _TABLE
    for code in elements:
        chain = with_commission(chain, Decimal(25), code, code)
    if basis is not None:
        chain = basis.apply(chain)
    run = SimpleNamespace(proration=SimpleNamespace(hourly=basis), chain=chain)
    return home_work_issues(cast("RunContext", run))


def _basis(pay: int, **changed: object) -> HomeWorkBasis:
    rules = present(_CCNL.parameters.home_work).model_copy(update=changed)
    return HomeWorkBasis(
        hours=None,
        divisor=Decimal(173),
        rules=rules,
        facts=HomeWorkFacts(Decimal(pay)),
        fund_elements=frozenset({"ebna_element", "sanarti_element"}),
    )


def test_an_inside_worker_has_no_reading() -> None:
    """By the month or by the hour."""
    assert _found(None, "ebna_element") == ()
    assert _found(HourlyBasis(hours=Decimal(8), divisor=Decimal(173))) == ()


def test_the_refund_and_the_elements_are_said() -> None:
    """The amounts of the run, and those of the other reading."""
    refund, elements = _found(_basis(1000), "ebna_element", "sanarti_element")

    assert (refund.code, elements.code) == (EXPENSES_TAXED, FUND_ELEMENTS)
    assert "on the other reading 31.50 would be out of both bases" in refund.message
    assert "funds, 50, are paid whole" in elements.message
    assert "on the other reading 50 and those percentages" in elements.message
    for issue in (refund, elements):
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.cause is IssueCause.RULE
        assert issue.capability == "base_salary"
        assert not issue.blocks


def test_a_reading_not_applied_is_not_said() -> None:
    """No element, then no refund, then no work."""
    unpaid = _basis(1000, expenses_share=None)

    assert [i.code for i in _found(_basis(1000))] == [EXPENSES_TAXED]
    assert [i.code for i in _found(unpaid, "ebna_element")] == [FUND_ELEMENTS]
    assert _found(_basis(0), "ebna_element") == ()
