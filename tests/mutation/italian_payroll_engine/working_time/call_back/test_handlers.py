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
from functools import cache

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import CallBackEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod, OvertimeEarning
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    _Rule,
)
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.working_time.call_back.handlers import _handle_call_back
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_ANCE = "edilizia-ance-impiegati"
_HIRED = date(2025, 9, 1)
_DAY = date(2026, 3, 10)
_PAID = date(2026, 3, 27)
_MARCH = CompetencePeriod(year=2026, month=3)


@cache
def _hourly() -> HourlyTerms:
    """Return the hourly terms of a March 2026 run of the level 3 impiegato.

    Returns:
        Those the run builds for its events, kept from an overtime of the day.
    """
    seen: list[HourlyTerms] = []
    original = HourlyTerms.base

    def keep(self: HourlyTerms, *args: object, **kwargs: object) -> object:
        seen.append(self)
        return original(self, *args, **kwargs)  # type: ignore[arg-type]

    request = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=_PAID,
        employment=Employment(
            ccnl_id=_ANCE,
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED),
            full_time_week_days=5,
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(events=(OvertimeEvent(_DAY, Decimal(1)),)),
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(HourlyTerms, "base", keep)
        PayrollEngine.bundled().calculate_period(request)
    return seen[0]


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


def _resolver(tax: str, contribution: str, tfr: str) -> PolicyResolver:
    rule = _Rule.from_dict({
        "policy_id": "test/overtime",
        "policy_version": "1",
        "kinds": ["overtime_earning"],
        "effective_from": "2000-01-01",
        "effective_until": None,
        "tax": tax,
        "contribution": contribution,
        "tfr": tfr,
        "cost": "employee_cash",
        "legal_basis": "test",
    })
    return PolicyResolver([rule])


@pytest.mark.parametrize(
    ("at_night", "hours", "amount"),
    [(False, "2", "22.91"), (True, "3", "34.37")],
    ids=["day", "night"],
)
def test_the_call_pays_its_hours_at_the_normal_rate(
    at_night: bool, hours: str, amount: str
) -> None:
    """Earning, posting and decision of two hours by day, three at night."""
    hourly = _hourly()
    pay = Decimal(amount)
    effect = _handle_call_back(CallBackEvent(_DAY, at_night=at_night), _ctx(hourly))

    assert effect.items == [
        OvertimeEarning(
            item_id="ev1_call_back",
            competence_period=_MARCH,
            payment_date=_PAID,
            quantity=Decimal(hours),
            amount=pay,
            source=f"call after the working hours: {hours} h at 11.46",
        )
    ]
    assert effect.intents == [
        PostingIntent(
            entry_id="cash_ev1_call_back",
            source_item_id="ev1_call_back",
            pay_item_kind="overtime_earning",
            account=AccountKind.CASH_EARNINGS,
            amount=pay,
            policy_decision_id="it/earning/supplement",
        )
    ]
    clause = load_ccnl(_ANCE).work_rules
    assert clause is not None
    assert clause.call_back is not None
    assert effect.decisions == [
        CalculationDecision(
            capability="overtime",
            status=CalculationStatus.FINAL,
            reason_code="call_back_paid",
            rule=f"{hourly.ruleset}:work_rules.call_back",
            rule_version=hourly.version,
            amount=pay,
            inputs={
                "hours": Decimal(hours),
                "hourly_base": Decimal("1982.05") / Decimal(173),
            },
            source=clause.call_back.provenance.location,
        )
    ]
    # The bundled policy leaves an occasional overtime out of the TFR.
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        pay,
        pay,
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("tax", "contribution", "tfr", "share"),
    [("ordinary", "included", "included", 1), ("exempt", "excluded", "excluded", 0)],
    ids=["in-every-base", "in-no-base"],
)
def test_each_base_takes_the_pay_only_as_the_policy_says(
    tax: str, contribution: str, tfr: str, share: int
) -> None:
    """A policy with the pay in all three bases, and one with it in none."""
    ctx = _ctx(_hourly(), _resolver(tax, contribution, tfr))
    effect = _handle_call_back(CallBackEvent(_DAY), ctx)
    added = Decimal("22.91") * share

    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        added,
        added,
        added,
    )


@pytest.mark.parametrize(
    "ccnl_id", [None, "commercio-confcommercio"], ids=["no-ccnl", "no-clause"]
)
def test_a_ccnl_without_the_clause_refuses_the_call(ccnl_id: str | None) -> None:
    """Nothing is paid in silence for a clause the CCNL does not have."""
    ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)

    with pytest.raises(InvalidInputError, match="no rule for a call") as raised:
        _handle_call_back(CallBackEvent(_DAY), _ctx(HourlyTerms(ccnl=ccnl)))

    assert (raised.value.field, raised.value.feature) == (
        "CallBackEvent",
        "overtime",
    )


def test_a_base_that_cannot_be_derived_names_the_day_of_the_call() -> None:
    """Without a pay chain the base is not derived: the field and day say so."""
    ctx = _ctx(replace(_hourly(), chain=None))

    with pytest.raises(MissingRuleError, match=r"CallBackEvent\.event_date") as raised:
        _handle_call_back(CallBackEvent(_DAY), ctx)

    assert (raised.value.feature, raised.value.as_of) == ("overtime", _DAY)
