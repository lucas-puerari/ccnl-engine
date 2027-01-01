"""Post the construction agreement's absence premiums without repricing a payslip."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.hourly.absence.handlers import post_absence
from italian_payroll_engine.compensation.hourly.absence.rules import absence_terms
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.inputs import ContributableHours, WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    HourlyPercentageEarning,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.hourly.absence.rules import AbsenceTerms
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_D = Decimal
_DAY = date(2026, 3, 9)
_PAYMENT = date(2026, 3, 27)


def _context(hours: int) -> tuple[AbsenceTerms, _EventHandlerCtx]:
    """Use a CNA level 3 worker with the stated ordinary hours in March.

    Returns:
        The absence terms and context for posting an event.
    """
    request = PeriodCalculationRequest(
        ccnl_id="edilizia-artigianato-cna",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        period_id=PeriodId(2026, 3),
        payment_date=_PAYMENT,
        employer=EmployerProfile(headcount=Headcount(10)),
        ordinary_hours_worked=ContributableHours(_D(hours)),
    )
    run = build_context(request, bundled_repository(), bundled_policies())
    var_pay = run.var_pay_rules
    ctx = event_context(
        run.cp,
        _PAYMENT,
        run.resolver,
        run.policy_context,
        fringe_threshold_of(
            var_pay.fringe_benefit, var_pay.year, with_children=False, missing_fact=None
        ),
    )
    terms = absence_terms(run)
    assert terms is not None
    return terms, replace(ctx, evt_id="march_injury")


def test_a_day_without_a_matching_band_does_not_change_the_effect() -> None:
    """No absence days means no accrual, with or without CNA terms."""
    terms, ctx = _context(8)
    for available in (None, terms):
        effect = EventEffect(tfr_delta=_D(100))
        post_absence(effect, available, "injury", (), None, ctx)
        assert effect == EventEffect(tfr_delta=_D(100))


@pytest.mark.parametrize("hours", [0, 8], ids=["no_work", "some_work"])
def test_injury_day_posts_riposi_and_cassa_but_leaves_the_tfr_base(hours: int) -> None:
    """CNA art. 28 and Allegato B: 8 x (1426.72 + 517.85) / 173 = €89.92.

    4.95% pays €4.45 and 18.5% pays €16.64; the 14.2% conventional net
    withholds €12.77 only when there was work. Otherwise the Cassa posting
    is marked for replacement with the actual net after taxes.
    """
    terms, ctx = _context(hours)
    effect = EventEffect(inps_delta=_D(100), irpef_delta=_D(200), tfr_delta=_D(300))
    post_absence(effect, terms, "injury", ((_DAY, 0),), None, ctx)
    riposi, cassa, withheld = effect.items
    assert isinstance(riposi, HourlyPercentageEarning)
    assert isinstance(cassa, HourlyPercentageEarning)
    assert isinstance(withheld, EmployeeWithholdingItem)
    assert (riposi.item_id, cassa.item_id, withheld.item_id) == (
        "march_injury_riposi_annui_injury0",
        "march_injury_cassa_edile_injury0",
        "march_injury_cassa_edile_injury0_accrual",
    )
    assert (riposi.quantity, cassa.quantity, withheld.quantity) == (_D(8), _D(8), _D(1))
    assert (riposi.amount, cassa.amount) == (_D("4.45"), _D("16.64"))
    for item, posting in zip(effect.items, effect.intents, strict=True):
        assert (item.competence_period, item.payment_date) == (ctx.cp, _PAYMENT)
        assert posting.source_item_id == item.item_id
        assert posting.amount == item.amount
        assert posting.policy_decision_id is not None
    assert tuple(p.account for p in effect.intents) == (
        AccountKind.CASH_EARNINGS,
        AccountKind.CASH_EARNINGS,
        AccountKind.BILATERAL_FUND_EMPLOYEE,
    )
    assert effect.inps_delta == _D("121.09")
    assert effect.irpef_delta == _D("221.09")
    assert effect.tfr_delta == _D(300)

    rest, accrual = effect.decisions
    for decision, item, code in zip(
        effect.decisions, (riposi, cassa), ("RIPOSI_ANNUI", "CASSA_EDILE"), strict=True
    ):
        assert decision.capability == "workplace_injury"
        assert decision.status is CalculationStatus.FINAL
        assert decision.reason_code == "hourly_percentage_on_absence"
        assert decision.rule == f"{terms.rule}:hourly_pay.percentages[{code}].absence"
        assert decision.rule_version == terms.rule_version
        assert decision.amount == item.amount
        assert decision.source is not None
    inputs = {"band": "0", "hours": _D(8), "base": _D("89.92")}
    assert rest.inputs == {**inputs, "rate": _D("0.0495")}
    if hours:
        assert withheld.amount == _D("12.77")
        assert accrual.inputs == {
            **inputs,
            "rate": _D("0.185"),
            "net_rate": _D("0.142"),
            "accrual": _D("12.77"),
        }
    else:
        assert accrual.inputs == {
            **inputs,
            "rate": _D("0.185"),
            "accrual_item": withheld.item_id,
        }
