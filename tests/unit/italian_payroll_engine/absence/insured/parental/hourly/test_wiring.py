"""Direct checks of hourly parental leave at the handler boundary."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.base.rules import LeaveBase
from italian_payroll_engine.absence.insured.handlers import _decision
from italian_payroll_engine.absence.insured.parental.hourly import handlers
from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.absence.insured.parental.hourly.rules import hourly_top_up
from italian_payroll_engine.absence.insured.parental.income.rules import income_check
from italian_payroll_engine.absence.insured.parental.top_up.rules import ParentalTopUp
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.integration.italian_payroll_engine.absence.insured.parental.hourly.test_handlers import (  # noqa: E501
    _leave,
)
from tests.unit.italian_payroll_engine.absence.insured import test_terms_of_the_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_SPAN = (date(2026, 3, 2), date(2026, 3, 3))


def test_day_hours_rejects_a_period_below_the_national_minimum() -> None:
    """Four hours fail a five-hour minimum with the parental field and feature."""
    terms = insured_terms(test_terms_of_the_run._context())
    clause = ParentalHourlyClause(
        day_hours=Decimal(8),
        minimum_daily_hours=Decimal(5),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    with pytest.raises(InvalidInputError) as error:
        handlers._day_hours(_leave(2), replace(terms, hourly_clause=clause))
    assert (error.value.feature, error.value.field) == (
        "parental_leave",
        "HourlyParentalLeaveEvent.hours",
    )


@pytest.mark.parametrize("mode", ["national", "general", "outside"])
def test_hourly_parental_passes_the_whole_dated_leave_to_pay(
    mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two four-hour days at 80% of €100 per full day give €80 INPS."""
    terms = insured_terms(
        test_terms_of_the_run._context(ccnl_id="autorimesse-ic35", level_code="C4")
    )
    if mode == "national":
        clause = ParentalHourlyClause(
            day_hours=Decimal(8),
            local_agreement_optional=True,
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
        )
        terms = replace(terms, employed=_SPAN, hourly_clause=clause)
        rule = present(present(terms.rules).parental)
    elif mode == "general":
        terms = replace(terms, employed=_SPAN, rules=None, hourly_clause=None)
        rule = None
    else:
        terms = replace(terms, employed=(date(2026, 4, 1), date(2026, 4, 30)))
        rule = None
    ctx = cast("_EventHandlerCtx", SimpleNamespace(insured=terms, hourly=None))
    event = _leave(2, 3)
    if mode == "outside":
        with pytest.raises(InvalidInputError) as error:
            handlers._handle_hourly_parental(event, ctx)
        assert (error.value.feature, error.value.field) == (
            "parental_leave",
            "HourlyParentalLeaveEvent",
        )
        return
    base = Mock(return_value=LeaveBase(Decimal(100)))
    top_up = Mock(wraps=hourly_top_up)
    decision = Mock(wraps=_decision)
    income = Mock(wraps=income_check)
    monkeypatch.setattr(handlers, "leave_base", base)
    monkeypatch.setattr(handlers, "hourly_top_up", top_up)
    monkeypatch.setattr(handlers, "_decision", decision)
    monkeypatch.setattr(handlers, "income_check", income)
    monkeypatch.setattr(handlers, "_deduction", Mock(return_value=Decimal(100)))
    monkeypatch.setattr(handlers, "post_lines", Mock(return_value=EventEffect()))

    result = handlers._handle_hourly_parental(event, ctx)

    assert (
        base.call_args.kwargs["field"] == "HourlyParentalLeaveEvent.parental_base_pay"
    )
    assert income.call_args.args[1] == list(_SPAN)
    assert top_up.call_args.args[2:] == (
        _SPAN,
        Decimal(100),
        rule,
        Decimal("0.30"),
        terms.pay,
    )
    assert decision.call_args.args[3] == InsuredPay(
        Decimal(8), Decimal(100), Decimal(80), 2
    )
    facts = {i.fact: i.cause for i in result.issues}
    if mode == "national":
        assert "local_hourly_agreement" not in facts
        assert facts["topped_up_days_before"] is IssueCause.FACT
    else:
        assert facts["local_hourly_agreement"] is IssueCause.FACT
        assert "topped_up_days_before" not in facts


def test_hourly_parental_deduction_converts_the_hourly_quota_to_a_day() -> None:
    """€1,600 / 160 times 8 gives €80 daily; four of eight hours cost €40."""
    terms = insured_terms(test_terms_of_the_run._context())
    pay = replace(
        present(terms.pay),
        chain=MonthlyPayChain(Decimal(1600), Decimal(0), ()),
        quota=DailyQuota(
            DailyDivisorMethod.BY_HOURLY, Decimal(160), daily_hours=Decimal(8)
        ),
    )
    terms = replace(
        terms,
        pay=pay,
        hourly_clause=ParentalHourlyClause(
            daily_quota_hours=True,
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
        ),
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(insured=terms))
    day = _SPAN[0]

    assert handlers._deduction(_leave(2), (day, day), terms, ctx) == Decimal(40)


@pytest.mark.parametrize(
    ("by_father", "rate", "noticed"),
    [(True, "0.5", False), (None, "0.4", True)],
)
def test_hourly_parental_takes_the_top_up_of_the_parent(
    by_father: bool | None,
    rate: str,
    *,
    noticed: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The rule of the father for his leave; the notice when he is not stated."""
    terms = insured_terms(
        test_terms_of_the_run._context(ccnl_id="autorimesse-ic35", level_code="C4")
    )
    source = RuleProvenance(status=ProvenanceStatus.MISSING)
    general, father = (
        ParentalTopUp(rate=Decimal(r), provenance=source) for r in ("0.4", "0.5")
    )
    rules = present(terms.rules).model_copy(
        update={"parental": general, "parental_father": father}
    )
    ctx = cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            insured=replace(terms, employed=_SPAN, rules=rules), hourly=None
        ),
    )
    top_up = Mock(return_value=(Decimal(5), Decimal(1)))
    monkeypatch.setattr(handlers, "hourly_top_up", top_up)
    monkeypatch.setattr(handlers, "_deduction", Mock(return_value=Decimal(100)))
    monkeypatch.setattr(handlers, "post_lines", Mock(return_value=EventEffect()))

    event = replace(_leave(2, 3), taken_by_father=by_father)
    result = handlers._handle_hourly_parental(event, ctx)

    assert top_up.call_args.args[4].rate == Decimal(rate)
    codes = {i.code for i in result.issues}
    assert ("parental_parent_unknown" in codes) is noticed

    top_up.return_value = (Decimal(0), Decimal(0))
    result = handlers._handle_hourly_parental(event, ctx)
    assert "parental_parent_unknown" not in {i.code for i in result.issues}
