"""What a run of the year after the conguaglio withholds of a deferred IRPEF."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from italian_payroll_engine.withholding.deferral.services import post_deferred
from tests.unit.italian_payroll_engine.builders import run_context
from tests.unit.italian_payroll_engine.withholding.deferral.builders import (
    opening_with_deferral,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _march(opening: PeriodState | None = None) -> RunContext:
    return run_context(opening_state=opening or opening_with_deferral("300"))


def _shortfall(tax_year: int) -> DeferredShortfall:
    return DeferredShortfall(
        tax_year=tax_year,
        signed_on=date(tax_year, 12, 10),
        deferred_from=date(tax_year, 12, 1),
        irpef=Decimal(50),
    )


def test_a_pay_that_covers_it_withholds_it_whole() -> None:
    """300 of 2025: nothing is left to carry."""
    postings = post_deferred(_march(), Decimal(1000))

    assert postings.items[0].amount == Decimal(300)
    assert postings.remaining == ()


@pytest.mark.parametrize(
    ("available", "principal", "lines"),
    [("101.50", "100", 2), ("0.10", "0.09", 1)],
    ids=["with-its-interest", "interest-under-a-cent"],
)
def test_what_the_pay_does_not_cover_is_kept(
    available: str, principal: str, lines: int
) -> None:
    """Three months at 0.50%: 101.50 takes 100; no line of interest at zero."""
    postings = post_deferred(_march(), Decimal(available))

    assert len(postings.items) == lines
    assert postings.items[0].amount == Decimal(principal)
    (left,) = postings.remaining
    assert left.irpef == 300 - Decimal(principal)


def test_a_deferral_not_yet_due_is_kept_and_the_new_one_follows() -> None:
    """That of 2026 is withheld in 2027; one opened now goes after it."""
    opened = _shortfall(2026)
    ctx = _march(PeriodState.zero())

    assert post_deferred(ctx, Decimal(1000)).remaining == ()
    assert post_deferred(ctx, Decimal(1000), opened).remaining == (opened,)
    later = post_deferred(_march(), Decimal(0), opened)
    assert [d.tax_year for d in later.remaining] == [2025, 2026]
    assert later.items == ()


def test_a_carried_deferral_of_the_year_waits_on_a_run_that_is_not_the_last() -> None:
    """Withheld from 2027: a 2026 run with pay leaves it as it is."""
    waiting = _shortfall(2026)
    cash = TaxCashState(
        tax_year=2026,
        obligations=EmploymentObligations(deferred_shortfall=(waiting,)),
    )
    ctx = _march(PeriodState(cash=cash))

    postings = post_deferred(ctx, Decimal(1000))

    assert postings.remaining == (waiting,)
    assert (postings.items, postings.decisions) == ((), ())
