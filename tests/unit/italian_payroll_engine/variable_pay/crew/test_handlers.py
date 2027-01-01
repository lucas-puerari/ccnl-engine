"""Tests for the share of the pay of an absent member of a crew.

Federmeccanica, Section four, Title II art. 9, steel plants: the global pay
the absent member would have had for the day is shared in equal parts among
the members of the crew who did the work.  86.20 among three is 28.7333,
28.73 each.  It is pay of the work done: INPS, IRPEF and TFR all take it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import AbsentTeammateEvent
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import BonusEarning, CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.variable_pay.crew.handlers import _handle_absent_teammate
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_METAL = "metalmeccanico-federmeccanica"
_DAY = date(2026, 9, 10)
_PAID = date(2026, 10, 5)
_SEPTEMBER = CompetencePeriod(year=2026, month=9)
_EVENT = AbsentTeammateEvent(_DAY, Decimal("86.20"), 3)
_SHARE = Decimal("28.73")


def _ctx(hourly: HourlyTerms) -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="ev1",
        cp=_SEPTEMBER,
        payment_date=_PAID,
        resolver=bundled_policies(),
        context=PolicyContext(year=2026, as_of=_DAY),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        hourly=hourly,
    )


def test_each_of_the_crew_is_paid_an_equal_part_in_every_base() -> None:
    """Earning, posting, bases and decision of a third of 86.20."""
    ccnl, _ = with_subsector(load_ccnl(_METAL), "steel", None)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.crew_cover is not None
    hourly = HourlyTerms(ccnl=ccnl, ruleset="metal", version="v7")

    effect = _handle_absent_teammate(_EVENT, _ctx(hourly))

    assert effect.items == [
        BonusEarning(
            item_id="ev1_crew_share",
            competence_period=_SEPTEMBER,
            payment_date=_PAID,
            quantity=Decimal(1),
            amount=_SHARE,
            kind="commission_earning",
            source="share of the pay of an absent member of the crew",
        )
    ]
    assert effect.intents == [
        PostingIntent(
            entry_id="cash_ev1_crew_share",
            source_item_id="ev1_crew_share",
            pay_item_kind="commission_earning",
            account=AccountKind.CASH_EARNINGS,
            amount=_SHARE,
            policy_decision_id="it/earning/ordinary",
        )
    ]
    assert (effect.inps_delta, effect.tfr_delta, effect.irpef_delta) == (
        _SHARE,
        _SHARE,
        _SHARE,
    )
    assert effect.decisions == [
        CalculationDecision(
            capability="absent_teammate",
            status=CalculationStatus.FINAL,
            reason_code="crew_share_paid",
            rule="metal:work_rules.crew_cover",
            rule_version="v7",
            amount=_SHARE,
            inputs={"absent_pay": Decimal("86.20"), "sharers": Decimal(3)},
            source=ccnl.work_rules.crew_cover.provenance.location,
        )
    ]


@pytest.mark.parametrize(
    "subsector", [None, "general"], ids=["no-ccnl", "no-steel-plant"]
)
def test_only_the_steel_plants_share_the_pay(subsector: str | None) -> None:
    """Elsewhere nothing is paid in silence: the missing clause is named."""
    ccnl = (
        None
        if subsector is None
        else with_subsector(load_ccnl(_METAL), subsector, None)[0]
    )
    ctx = _ctx(HourlyTerms(ccnl=ccnl, ruleset="metal"))

    with pytest.raises(
        MissingRuleError, match=r"of the crew for this EmployerProfile\.subsector"
    ) as raised:
        _handle_absent_teammate(_EVENT, ctx)

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "absent_teammate")
