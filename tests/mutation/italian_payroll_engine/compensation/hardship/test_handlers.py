"""Direct checks of hardship event postings and independent payroll bases."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hardship import handlers
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.treatment.models import EventTreatment
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)
from tests.mutation.italian_payroll_engine.compensation.hardship import (
    test_ance_hardship as cases,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL


@pytest.mark.parametrize("missing", ["agreement", "rules", "chain"])
def test_missing_hardship_configuration(missing: str) -> None:
    """The handler requires the agreement, its rule and a pay chain."""
    ccnl = load_ccnl(
        "metalmeccanico-federmeccanica" if missing == "rules" else "edilizia-ance"
    )
    chain = MonthlyPayChain(Decimal(1730), Decimal(0), ())
    terms = HourlyTerms(
        ccnl=None if missing == "agreement" else ccnl,
        chain=None if missing == "chain" else chain,
    )
    with pytest.raises(InvalidInputError) as caught:
        handlers._handle_hardship_work(
            cases._event("pioggia_neve"), replace(context(), hourly=terms)
        )
    assert (caught.value.code, caught.value.field, caught.value.feature) == (
        "invalid_input",
        "HardshipWorkEvent",
        "hardship_allowance",
    )


def _with_preferred_hardship(ccnl: CCNL) -> CCNL:
    """Provide a top-level rule whose rain share differs from the hourly rule.

    Returns:
        The agreement with both rule locations populated.
    """
    hourly = ccnl.parameters.hourly_pay
    assert hourly is not None
    rules = hourly.hardship
    assert rules is not None
    rain = rules.item("pioggia_neve")
    assert rain is not None
    top = rules.model_copy(
        update={
            "items": (
                rain.model_copy(update={"rate": Decimal(".05")}),
                *(item for item in rules.items if item is not rain),
            )
        }
    )
    return ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update={"hardship": top})}
    )


@pytest.mark.parametrize(
    ("top", "rain", "total", "rate", "path"),
    [
        (False, "3.23", "35.57", "0.04", "hourly_pay.hardship"),
        (True, "4.04", "36.38", "0.05", "hardship"),
    ],
)
def test_posts_individually_rounded_shares(
    monkeypatch: pytest.MonkeyPatch,
    *,
    top: bool,
    rain: str,
    total: str,
    rate: str,
    path: str,
) -> None:
    """8 x 10.1 x .4003 = 32.34424; rain pays 3.232 or 4.04 before rounding."""
    ccnl = load_ccnl("edilizia-ance")
    if top:
        ccnl = _with_preferred_hardship(ccnl)
    chain = MonthlyPayChain(Decimal(1730), Decimal(0), ())
    counted = replace(chain, base=Decimal("1747.30"))
    profit = Mock(return_value=counted)
    monkeypatch.setattr(handlers, "with_contractual_profit", profit)
    terms = HourlyTerms(
        ccnl=ccnl,
        chain=chain,
        level_code="2",
        roles=frozenset({"driver"}),
        work_province="IT-MI",
        ruleset="ccnl/fixture",
        version="1",
    )
    ctx = replace(context(), hourly=terms)
    event = cases._event(
        "galleria_fronte",
        "pioggia_neve",
        local_rates={"galleria_fronte": Decimal(".4003")},
    )
    effect = handlers._handle_hardship_work(event, ctx)
    profit.assert_called_once_with(
        chain, ccnl, "2", frozenset({"driver"}), event.event_date
    )
    items = effect.items
    amounts = (Decimal("32.34"), Decimal(rain))
    ids = (f"{ctx.evt_id}_galleria_fronte", f"{ctx.evt_id}_pioggia_neve")
    assert tuple(item.item_id for item in items) == ids
    assert tuple(item.amount for item in items) == amounts
    assert tuple(item.quantity for item in items) == (Decimal(8), Decimal(8))
    assert tuple(item.payment_date for item in items) == (
        ctx.payment_date,
        ctx.payment_date,
    )
    for intent, item_id, amount in zip(effect.intents, ids, amounts, strict=True):
        assert (intent.entry_id, intent.source_item_id, intent.pay_item_kind) == (
            f"cash_{item_id}",
            item_id,
            "hourly_percentage_earning",
        )
        assert (intent.account, intent.amount) == (AccountKind.CASH_EARNINGS, amount)
        assert intent.policy_decision_id is not None
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal(total),
        Decimal(total),
        Decimal("32.34"),
    )
    (decision,) = effect.decisions
    assert (decision.rule, decision.rule_version) == (f"ccnl/fixture:{path}", "1")
    assert (decision.reason_code, decision.capability, decision.status) == (
        "hardship_allowance_paid",
        "hardship_allowance",
        CalculationStatus.FINAL,
    )
    assert dict(decision.inputs) == {
        "hours": Decimal(8),
        "paid_hours": "8,8",
        "hourly_base": Decimal("10.1"),
        "conditions": "galleria_fronte,pioggia_neve",
        "rates": f"0.4003,{rate}",
    }
    assert decision.amount == Decimal(total)
    rules = ccnl.parameters.hardship
    if rules is None:
        hourly = ccnl.parameters.hourly_pay
        assert hourly is not None
        rules = hourly.hardship
    assert rules is not None
    assert decision.source is rules.provenance.location


def test_cash_survives_exclusion_from_all_bases(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The half-day dive pays 4 hours at 10 regardless of tax treatment."""
    monkeypatch.setattr(
        handlers,
        "_treatment_from_resolution",
        Mock(return_value=EventTreatment(inps=False, tfr=False, irpef=False)),
    )
    terms = HourlyTerms(
        ccnl=load_ccnl("edilizia-ance"),
        chain=MonthlyPayChain(Decimal(1730), Decimal(0), ()),
    )
    event = cases._event("palombaro", dives=1, dive_hours=Decimal(1))
    posted = handlers._handle_hardship_work(event, replace(context(), hourly=terms))
    assert (posted.inps_delta, posted.tfr_delta, posted.irpef_delta) == (
        Decimal(0),
    ) * 3
    (item,) = posted.items
    (decision,) = posted.decisions
    assert (item.quantity, item.amount) == (Decimal(4), Decimal(40))
    assert (decision.inputs["hours"], decision.inputs["paid_hours"]) == (
        Decimal(8),
        "4",
    )
