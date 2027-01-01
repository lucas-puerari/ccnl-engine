"""Disciplinary fine caps and their reported calculation inputs."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import patch

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.personal_withholding.fine import handlers
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.provenance.source.models import SourceLocation


_DAY = date(2026, 1, 15)


def test_monthly_cap_includes_cash_allowances() -> None:
    """Five thirtieths of (2400 + 300 + 300) is 500."""
    allowance = cast("Allowance", SimpleNamespace(in_kind=False))
    chain = MonthlyPayChain(
        base=Decimal(2400),
        seniority=Decimal(300),
        allowances=((allowance, Decimal(300)),),
    )
    terms = HourlyTerms(
        ccnl=load_ccnl("forze-polizia-ordinamento-civile"),
        level_code="AGENTE",
        month_chain=chain,
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    limit = handlers._monthly_limit(DisciplinaryFineEvent(_DAY, Decimal(600)), ctx)
    assert limit is not None
    assert limit.amount == Decimal(500)
    assert limit.inputs == {
        "fixed_monthly_pay": Decimal(3000),
        "cap_thirtieths": Decimal(5),
        "cap": Decimal(500),
    }


def test_derived_cap_reports_hours_and_divisor(monkeypatch: pytest.MonkeyPatch) -> None:
    """A derived four-hour ceiling reports its hours, cap and divisor."""
    source = cast("SourceLocation", SimpleNamespace(section="Art. 1"))
    monkeypatch.setattr(
        handlers,
        "derived_fine_cap",
        lambda *_: (Decimal(40), Decimal(156), source, "36 * 52 / 12"),
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=HourlyTerms()))
    limit = handlers._limit(DisciplinaryFineEvent(_DAY, Decimal(100)), ctx)
    assert limit.inputs == {
        "cap_hours": Decimal(4),
        "cap": Decimal(40),
        "derived_divisor": Decimal(156),
    }
    (issue,) = limit.issues
    assert issue.message.endswith("this is not an overtime or premium hourly base")


def test_hourly_base_request_identifies_fine_field_and_capability() -> None:
    """The hourly-base request identifies the caller for any derivation error."""
    terms = HourlyTerms()
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    with patch.object(
        HourlyTerms, "base", return_value=SimpleNamespace(rate=Decimal(10))
    ) as base:
        limit = handlers._limit(DisciplinaryFineEvent(_DAY, Decimal(100)), ctx)

    assert limit.amount == Decimal(40)  # Four hours at 10 per hour.
    base.assert_called_once_with(
        _DAY, "DisciplinaryFineEvent.amount", "disciplinary_fine"
    )


def test_missing_monthly_pay_explains_unchecked_cap() -> None:
    """The notice identifies the fixed monthly pay missing from the cap."""
    terms = HourlyTerms(
        ccnl=load_ccnl("forze-polizia-ordinamento-civile"), level_code="AGENTE"
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    limit = handlers._monthly_limit(DisciplinaryFineEvent(_DAY, Decimal(600)), ctx)
    assert limit is not None
    (issue,) = limit.issues
    assert issue.message == (
        "Fixed monthly pay is unavailable for the special disciplinary fine cap."
    )
