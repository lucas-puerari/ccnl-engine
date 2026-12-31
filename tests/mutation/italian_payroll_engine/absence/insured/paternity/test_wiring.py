"""Direct paternity handler checks of bounded deductions and their TFR units."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.base.rules import LeaveBase
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    MaternityHoliday,
)
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.paternity import handlers
from italian_payroll_engine.absence.insured.paternity.models import PaternityRules
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.events import PaternityLeaveEvent
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.mutation.italian_payroll_engine.absence.insured import test_terms_of_the_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


@pytest.mark.parametrize(
    ("employer_day", "room", "statutory", "own"),
    [(False, 80, 80, 0), (True, 80, 80, 0), (True, 180, 100, 80)],
)
def test_paternity_keeps_the_capped_statutory_deduction_and_all_units(
    employer_day: bool,
    room: int,
    statutory: int,
    own: int,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With €80 room, all goes to INPS; €180 leaves €80 for the employer.

    One or two €10 TFR units add to the existing €5, even when the deduction
    cap leaves nothing to deduct and repay on the employer's second day.
    """
    terms = insured_terms(test_terms_of_the_run._context())
    assert terms.rules is not None
    assert terms.pay is not None
    first, second = date(2026, 11, 2), date(2026, 11, 3)
    source = RuleProvenance(status=ProvenanceStatus.MISSING)
    maternity = MaternityRules(
        paternity_holiday=MaternityHoliday(rate=Decimal(1), provenance=source),
        provenance=source,
    )
    rules = terms.rules.model_copy(
        update={
            "paternity": PaternityRules(
                employer_days=1, effective_from=second, provenance=source
            ),
            "maternity": maternity,
        }
    )
    pay = replace(
        terms.pay,
        chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        room=Decimal(room),
        tfr_share=Decimal(260),
    )
    terms = replace(
        terms, pay=pay, employer=None, rules=rules if employer_day else None
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(insured=terms))
    event = PaternityLeaveEvent(
        (first, second) if employer_day else (first,), days_taken_before=9
    )
    post = Mock(return_value=EventEffect(tfr_delta=Decimal(5)))
    monkeypatch.setattr(
        handlers, "leave_base", Mock(return_value=LeaveBase(Decimal(100)))
    )
    monkeypatch.setattr(handlers, "post_lines", post)

    result = handlers._handle_paternity_leave(event, ctx)

    assert result.decisions[0].inputs["deduction"] == Decimal(statutory)
    assert result.decisions[0].amount == Decimal(100)
    assert post.call_args.args[0][-1] == (
        "own",
        Decimal(own),
        "absence_integration_item",
        Decimal(1 if employer_day else 0),
    )
    assert result.tfr_delta == Decimal(25 if employer_day else 15)
