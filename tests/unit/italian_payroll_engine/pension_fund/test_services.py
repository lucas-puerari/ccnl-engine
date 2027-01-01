"""Pension bases and the deduction cap across payroll runs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.models import FundContributionBase
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import PensionFundTerms, resolve_terms
from italian_payroll_engine.pension_fund.services import (
    projected_adjustment,
    run_pension,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput


@pytest.fixture
def terms() -> PensionFundTerms:
    """Build the terms for the pension projection.

    Returns:
        Terms with a synthetic €10 fixed charge on the paid INPS base.
    """
    base = resolve_terms(
        load_ccnl("tabacco-apti"),
        PensionFundEnrolment("ALIFOND", Decimal("0.01"), tfr_to_fund=True),
        None,
        date(2026, 3, 1),
        ComplementaryPensionRules(
            deduction_cap=Decimal(5300), solidarity_rate=Decimal("0.10")
        ),
        apprentice=False,
    )
    return replace(
        base,
        fund=base.fund.model_copy(
            update={
                "contribution_base": FundContributionBase.INPS_BASE,
                "paid_month_only": True,
            }
        ),
        enrolled_monthly=Decimal(10),
    )


def _input(terms: PensionFundTerms, events: Decimal) -> _AmountsInput:
    return cast(
        "_AmountsInput",
        SimpleNamespace(
            pension=terms,
            opening=SimpleNamespace(
                earnings=SimpleNamespace(pension_deducted=Decimal(5280))
            ),
            contractual_fund=SimpleNamespace(amount=Decimal(0)),
            monthly_gross=Decimal(0),
            event_inps_base=events,
            tfr_pay=Decimal(0),
            additional_month=False,
            home_pension_ern_base=None,
            home_pension_employer_rate=None,
            upcoming_gross=Decimal(1000),
        ),
    )


@pytest.mark.parametrize(
    ("events", "employer", "employee"),
    [
        ("0", "0", "0"),
        ("1", "10.02", "0.01"),
        ("1000", "25", "10"),
    ],
)
def test_event_pay_opens_the_paid_month_base(
    terms: PensionFundTerms,
    events: str,
    employer: str,
    employee: str,
) -> None:
    """Zero owes no fixed charge; paid runs add 1.5% and 1% of the event base."""
    result = run_pension(_input(terms, Decimal(events)))
    assert result is not None
    assert result.base == Decimal(events)
    assert result.employer == Decimal(employer)
    assert result.employee == Decimal(employee)


def test_current_deduction_consumes_the_projected_headroom(
    terms: PensionFundTerms,
) -> None:
    """€5,280 plus €20 fills the cap; the next €15 employer share is taxable."""
    inp = _input(terms, Decimal(1000))
    result = run_pension(inp)
    assert result is not None
    assert result.deductible == Decimal(20)
    assert projected_adjustment(inp, result) == Decimal(15)


def test_the_home_worker_substitute_takes_its_own_base_and_rate(
    terms: PensionFundTerms,
) -> None:
    """1.74% of the 800 of ERN tariff is 13.92, with the 10 of the fund: 23.92."""
    on_minimum = replace(
        terms,
        fund=terms.fund.model_copy(
            update={"contribution_base": FundContributionBase.CONTRACTUAL_MINIMUM}
        ),
    )
    inp = cast("SimpleNamespace", _input(on_minimum, Decimal(1000)))
    inp.home_pension_ern_base = Decimal(800)
    inp.home_pension_employer_rate = Decimal("0.0174")

    result = run_pension(cast("_AmountsInput", inp))

    assert result is not None
    assert (result.base, result.employer) == (Decimal(800), Decimal("23.92"))
