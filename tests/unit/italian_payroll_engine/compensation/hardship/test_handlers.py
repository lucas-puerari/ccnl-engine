"""Cash postings for hourly hardship, independent of the payslip totals."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.hardship.handlers import _handle_hardship_work
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import HardshipWorkEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import HourlyPercentageEarning
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import event_hourly_terms
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_WOOD_STONE = "legno-lapidei-artigianato-confartigianato"
_DAY = date(2026, 1, 15)
_PAYMENT = date(2026, 1, 27)


def _context(
    slug: str, level: str, subsector: str | None = None, *, province: str | None = None
) -> _EventHandlerCtx:
    """Resolve hardship terms using a real January request.

    Returns:
        The handler context with no prior events in the period.
    """
    request = PeriodCalculationRequest(
        ccnl_id=slug,
        level_code=level,
        work_province=province,
        category=WorkerCategory.OPERAIO,
        period_id=PeriodId(year=2026, month=1),
        payment_date=_PAYMENT,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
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
    return replace(ctx, evt_id="january_work_1", hourly=event_hourly_terms(run))


def test_ance_posts_each_share_and_only_tunnel_pay_counts_for_tfr() -> None:
    """Arts. 20 and 24: Genoa tunnel 40%, rain 5%, on (1248.81 + 516.43) / 173."""
    ctx = _context("edilizia-ance", "2", province="IT-GE")
    event = HardshipWorkEvent(
        _DAY,
        Decimal(5),
        ("pioggia_neve", "galleria_fronte"),
        local_rates={"galleria_fronte": Decimal("0.40")},
    )
    result = _handle_hardship_work(event, ctx)
    # Five hours at January's €10.2037 yield €20.41 for the tunnel and €2.55 for rain.
    assert tuple(item.amount for item in result.items) == (
        Decimal("20.41"),
        Decimal("2.55"),
    )
    assert tuple(item.item_id for item in result.items) == (
        "january_work_1_galleria_fronte",
        "january_work_1_pioggia_neve",
    )
    for item, posting in zip(result.items, result.intents, strict=True):
        assert isinstance(item, HourlyPercentageEarning)
        assert item.quantity == Decimal(5)
        assert (item.competence_period, item.payment_date) == (ctx.cp, _PAYMENT)
        assert posting.source_item_id == item.item_id
        assert posting.entry_id == f"cash_{item.item_id}"
        assert posting.pay_item_kind == "hourly_percentage_earning"
        assert posting.account is AccountKind.CASH_EARNINGS
        assert posting.amount == item.amount
        assert posting.policy_decision_id is not None
    assert result.inps_delta == Decimal("22.96")
    assert result.irpef_delta == Decimal("22.96")
    assert result.tfr_delta == Decimal("20.41")
    (decision,) = result.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.capability == "hardship_allowance"
    assert decision.reason_code == "hardship_allowance_paid"
    assert decision.rule == f"{ctx.hourly.ruleset}:hourly_pay.hardship"
    assert decision.rule_version == ctx.hourly.version
    assert decision.amount == Decimal("22.96")
    assert decision.source is not None
    assert decision.inputs == {
        "hours": Decimal(5),
        "paid_hours": "5,5",
        "hourly_base": Decimal("1765.24") / 173,
        "conditions": "galleria_fronte,pioggia_neve",
        "rates": "0.40,0.05",
    }


def test_wood_uses_the_standalone_hazardous_work_clause() -> None:
    """Art. 80: six hours at 10% of €1639.71 / 174 gives €5.65."""
    ctx = _context(_WOOD_STONE, "D", "legno")
    event = HardshipWorkEvent(_DAY, Decimal(6), ("lavori_nocivi_pericolosi",))
    result = _handle_hardship_work(event, ctx)
    (item,) = result.items
    (decision,) = result.decisions
    assert (item.quantity, item.amount) == (Decimal(6), Decimal("5.65"))
    assert decision.amount == Decimal("5.65")
    assert decision.rule == f"{ctx.hourly.ruleset}:hardship"
    assert decision.inputs["rates"] == "0.10"


@pytest.mark.parametrize(
    ("slug", "level", "sector"),
    [
        (_WOOD_STONE, "5", "lapidei"),
        ("metalmeccanico-federmeccanica", "C3", None),
    ],
)
def test_agreements_without_a_hardship_clause_reject_the_event(
    slug: str,
    level: str,
    sector: str | None,
) -> None:
    """The wood-only percentage cannot be borrowed by stone or metal workers."""
    ctx = _context(slug, level, sector)
    event = HardshipWorkEvent(_DAY, Decimal(1), ("lavori_nocivi_pericolosi",))
    with pytest.raises(
        InvalidInputError, match="the CCNL of the run pays no hardship percentage"
    ) as caught:
        _handle_hardship_work(event, ctx)
    assert caught.value.field == "HardshipWorkEvent"
    assert caught.value.feature == "hardship_allowance"
