"""Tests for the hours a call back after the working hours adds.

Edilizia ANCE impiegati, art. 54 (testo coordinato of 24 March 2026): a sudden
call after the worker has left adds, on top of the overtime, two hours at the
normal rate by day and three at night.  Level 3, March 2026: 1,982.05 a month
over 173 hours (art. 44), 11.4569 an hour, so 22.91 by day and 34.37 by night.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import CallBackEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    _Rule,
)
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.period.step.input.terms.services import (
    event_hourly_terms,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.call_back.handlers import (
    CALL_BACK_PAID,
    _handle_call_back,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.builders import run_context

_DAY = date(2026, 3, 10)
_PAID = date(2026, 3, 27)
_MARCH = CompetencePeriod(year=2026, month=3)


def _ctx(
    hourly: HourlyTerms, resolver: PolicyResolver | None = None
) -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="ev1",
        cp=_MARCH,
        payment_date=_PAID,
        resolver=resolver or bundled_policies(),
        context=PolicyContext(year=2026, as_of=_DAY),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        hourly=hourly,
    )


@pytest.mark.parametrize(
    ("ccnl_id", "error", "message"),
    [
        pytest.param(None, InvalidInputError, "no rule for a call", id="no-ccnl"),
        pytest.param(
            "commercio-confcommercio",
            InvalidInputError,
            "no rule for a call",
            id="no-clause",
        ),
        pytest.param(
            "edilizia-ance-impiegati",
            MissingRuleError,
            "no verified hourly base",
            id="base-not-verified",
        ),
    ],
)
def test_a_ccnl_without_the_clause_refuses_the_call(
    ccnl_id: str | None,
    error: type[InvalidInputError | MissingRuleError],
    message: str,
) -> None:
    """Refuse the call if either the clause or its hourly base is missing.

    Nothing is paid in silence for a clause the CCNL does not have.
    """
    if ccnl_id == "edilizia-ance-impiegati":
        hourly = event_hourly_terms(run_context(ccnl_id, "3"))
        contract = present(hourly.ccnl)
        work = present(contract.work_rules)
        supplements = present(work.time_supplements).model_copy(
            update={"hourly_base_provenance": None}
        )
        work = work.model_copy(update={"time_supplements": supplements})
        hourly = replace(hourly, ccnl=contract.model_copy(update={"work_rules": work}))
    else:
        ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)
        hourly = HourlyTerms(ccnl=ccnl)

    with pytest.raises(error, match=message) as raised:
        _handle_call_back(CallBackEvent(_DAY), _ctx(hourly))

    if isinstance(raised.value, InvalidInputError):
        assert (raised.value.field, raised.value.feature) == (
            "CallBackEvent",
            "overtime",
        )
    else:
        assert isinstance(raised.value, MissingRuleError)
        assert raised.value.as_of == _DAY
        assert raised.value.feature == "overtime"
        assert raised.value.remediation == (
            "Pass CallBackEvent.event_date: the engine does not derive it here."
        )


@pytest.mark.parametrize(
    ("at_night", "hours", "amount"),
    [(False, 2, "22.91"), (True, 3, "34.37")],
    ids=["by-day", "by-night"],
)
def test_the_call_adds_its_hours_at_the_normal_pay(
    *, at_night: bool, hours: int, amount: str
) -> None:
    """1,982.05 over 173 hours: 11.4569 an hour, for two or three hours."""
    terms = event_hourly_terms(run_context("edilizia-ance-impiegati", "3"))

    effect = _handle_call_back(CallBackEvent(_DAY, at_night=at_night), _ctx(terms))

    (item,) = effect.items
    (intent,) = effect.intents
    (decision,) = effect.decisions
    assert (item.item_id, item.quantity, item.amount) == (
        "ev1_call_back",
        Decimal(hours),
        Decimal(amount),
    )
    assert item.source == f"call after the working hours: {hours} h at 11.46"
    assert (intent.account, intent.amount) == (
        AccountKind.CASH_EARNINGS,
        Decimal(amount),
    )
    assert intent.entry_id == "cash_ev1_call_back"
    assert intent.source_item_id == item.item_id
    assert intent.pay_item_kind == "overtime_earning"
    assert intent.policy_decision_id == "it/earning/supplement"
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal(amount),
        Decimal(amount),
        Decimal(0),
    )
    assert decision.reason_code == CALL_BACK_PAID
    assert decision.capability == "overtime"
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == Decimal(amount)
    assert decision.inputs["hours"] == Decimal(hours)
    assert (
        decision.inputs["hourly_base"]
        == terms.base(_DAY, "CallBackEvent.event_date", "overtime").rate
    )
    assert decision.rule == terms.rule_of("work_rules.call_back")
    assert decision.rule_version == terms.version
    assert decision.source is not None
    assert decision.source.section == "Art. 54 Lavoro straordinario, notturno e festivo"


def test_call_back_enters_only_the_bases_selected_by_policy() -> None:
    """With a TFR-only policy the two daytime hours add 22.91 only to TFR."""
    terms = event_hourly_terms(run_context("edilizia-ance-impiegati", "3"))
    resolver = PolicyResolver([
        _Rule(
            policy_id="call-back-tfr-only",
            policy_version="1",
            kinds=("overtime_earning",),
            effective_from=date(2026, 1, 1),
            effective_until=None,
            tax="exempt",
            contribution="excluded",
            tfr="included",
            cost="employee_cash",
            legal_basis="Synthetic call-back policy",
        )
    ])

    effect = _handle_call_back(CallBackEvent(_DAY), _ctx(terms, resolver))

    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal(0),
        Decimal(0),
        Decimal("22.91"),
    )
