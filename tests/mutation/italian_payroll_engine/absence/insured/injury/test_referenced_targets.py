"""Direct checks of the historical and base-only injury targets."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.reference.rules import on_prior_net_pay
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.waiting.rules import on_injury_base
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules

_ON = date(2026, 4, 1)


def _pay(base: int = 2400, seniority: int = 600) -> MonthPay:
    """Build ordinary pay.

    Returns:
        The month at a 30-day quota and 10% employee contribution.
    """
    return MonthPay(
        MonthlyPayChain(Decimal(base), Decimal(seniority), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal("0.10"),
    )


def _rail() -> InjuryRules:
    """Load the rail agreement.

    Returns:
        Its historical net injury rule.
    """
    work = load_ccnl("trasporto-ferroviario-agens").work_rules
    assert work is not None
    assert work.insured_absence is not None
    clause = work.insured_absence.injury
    assert clause is not None
    return clause


@pytest.mark.parametrize("gross", ["2400", "3600", "0"])
def test_historical_target_uses_the_stated_net_amount(gross: str) -> None:
    """Gross up at 10%; a stated zero is not the same as a missing average."""
    monthly = Decimal(gross)
    event = WorkInjuryEvent(
        _ON, _ON, prior_average_net_monthly_pay=monthly * Decimal("0.9")
    )
    rules, issues = on_prior_net_pay(_rail(), _pay(), event)
    assert rules is not None
    assert rules.integration_rate == rules.carenza_rate == monthly / 3000
    assert issues == ()


@pytest.mark.parametrize(("net", "base"), [(None, 2400), (Decimal(2700), 0)])
def test_fallback_keeps_the_current_rule(net: Decimal | None, base: int) -> None:
    """Unknown history or no current denominator does not block the run."""
    rule = _rail()
    event = WorkInjuryEvent(_ON, _ON, prior_average_net_monthly_pay=net)
    result, (notice,) = on_prior_net_pay(rule, _pay(base, 0), event)
    assert result is rule
    assert notice.code == "injury_prior_net_pay_fallback"
    assert not notice.blocks


def test_historical_fact_does_not_change_other_rules() -> None:
    """Ignore an average without a historical target, or without any top-up."""
    event = WorkInjuryEvent(_ON, _ON, prior_average_net_monthly_pay=Decimal(2700))
    for rule in (
        None,
        _rail().model_copy(update={"prior_net_pay": False}),
        _rail().model_copy(update={"integration_rate": None}),
    ):
        assert on_prior_net_pay(rule, _pay(), event) == (rule, ())


@pytest.mark.parametrize("invalid", [Decimal(-1), "2700"])
def test_historical_pay_rejects_an_invalid_fact(invalid: object) -> None:
    """Only a non-negative Decimal may be supplied."""
    with pytest.raises(InvalidInputError, match="prior_average_net_monthly_pay"):
        WorkInjuryEvent(
            _ON, _ON, prior_average_net_monthly_pay=cast("Decimal", invalid)
        )


def test_base_pay_does_not_include_seniority() -> None:
    """On EUR 2400 + 600 the target share is 80%, including waiting."""
    rule = _rail().model_copy(update={"base_pay_only": True})
    narrowed = on_injury_base(rule, _pay())
    assert narrowed.integration_rate == narrowed.carenza_rate == Decimal("0.8")
    empty = on_injury_base(rule, _pay(0, 0))
    assert empty.integration_rate == empty.carenza_rate == Decimal(1)
    assert on_injury_base(rule, None) is rule
