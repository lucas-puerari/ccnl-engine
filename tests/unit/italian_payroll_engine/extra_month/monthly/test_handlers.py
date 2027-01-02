"""The event that pays the ratei with the month, where the CCNL allows it."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import MonthlyRateiEvent
from italian_payroll_engine.extra_month.monthly.handlers import _handle_monthly_ratei
from italian_payroll_engine.extra_month.monthly.inputs import FEATURE
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
)

_EVENT = MonthlyRateiEvent(date(2026, 3, 15))


def _ctx(terms: HourlyTerms) -> object:
    return replace(handler_context(None), hourly=terms)


def test_the_consent_is_recorded_with_its_clause_and_pays_no_item() -> None:
    """A final decision on the month; the pay is posted by the run."""
    ccnl = load_ccnl("agenzie-viaggio-fiavet")
    clause = present(present(ccnl.work_rules).monthly_extra_months)
    terms = HourlyTerms(ccnl=ccnl, ruleset="ccnl/fiavet", version="3")

    effect = _handle_monthly_ratei(_EVENT, _ctx(terms))  # type: ignore[arg-type]

    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "monthly_ratei",
        None,
    )
    assert (decision.rule, decision.rule_version) == (
        "ccnl/fiavet:work_rules.monthly_extra_months",
        "3",
    )
    assert decision.inputs == {"month": "2026-03"}
    assert decision.source == clause.location
    assert effect.items == []
    assert effect.intents == []


@pytest.mark.parametrize(
    "ccnl_id", [None, "metalmeccanico-federmeccanica"], ids=["no_ccnl", "no_clause"]
)
def test_a_ccnl_without_the_clause_refuses_the_event(ccnl_id: str | None) -> None:
    """The employer may not pay the extra months by the month."""
    ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)

    with pytest.raises(MissingRuleError, match="by the month") as refused:
        _handle_monthly_ratei(_EVENT, _ctx(HourlyTerms(ccnl=ccnl)))  # type: ignore[arg-type]

    assert refused.value.as_of == date(2026, 3, 15)


def test_the_refusal_says_what_to_do() -> None:
    """The message, the feature and the way out are those of the monthly ratei."""
    with pytest.raises(MissingRuleError) as refused:
        _handle_monthly_ratei(_EVENT, _ctx(HourlyTerms()))  # type: ignore[arg-type]

    assert refused.value.detail == (
        "the CCNL does not let this employer pay the extra months by the month"
    )
    assert refused.value.feature == FEATURE
    assert refused.value.remediation == (
        "Leave the event out, or state the sub-sector of the employer."
    )
