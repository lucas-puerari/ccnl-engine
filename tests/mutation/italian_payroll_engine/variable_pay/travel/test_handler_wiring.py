"""Travel pricing and posting inputs at the event handler seam."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import partial
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.variable_pay.travel import handlers
from italian_payroll_engine.variable_pay.travel.handlers import (
    _daily_amount,
    _handle_travel_allowance,
)
from italian_payroll_engine.variable_pay.travel.inputs import DocumentedRefund
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.travel.mission.models import MissionDiaria
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _DAY,
    _RULES,
    _ccnl_trip,
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


@pytest.mark.parametrize(
    ("whole_days", "overnight", "expected"),
    [(1, True, "0"), (2, True, "55"), (2, False, "14.39")],
)
def test_daily_amount_respects_short_missions_and_fixed_overnight_rate(
    whole_days: int, overnight: bool, expected: str
) -> None:
    """One day is excluded; otherwise €55 overnight or one third of €43.16."""
    terms = _terms(
        mission_days_from=2,
        mission_diaria=MissionDiaria(),
        overnight=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(55)),
            )
        ),
    )
    trip = _ccnl_trip(days=1, mission_days=whole_days, meals=1, overnight=overnight)
    assert _daily_amount(trip, terms) == Decimal(expected)


@pytest.mark.parametrize("mode", ["daily", "meal", "documented"])
def test_undefined_legacy_section_reports_the_event_day(mode: str) -> None:
    """All three travel pricing paths identify the event date of a missing rule."""
    terms = _terms(legacy_section=_terms().rules)
    event = _ccnl_trip()
    if mode == "meal":
        event = replace(event, eligible_meal_expenses=Decimal(27))
    elif mode == "documented":
        event = replace(
            event, documented_refund=DocumentedRefund("taxi", Decimal(31), Decimal(30))
        )
    price = (
        partial(_daily_amount, event, terms)
        if mode == "daily"
        else partial(_handle_travel_allowance, event, _handler_context(terms))
    )
    with pytest.raises(MissingRuleError) as error:
        price()
    assert (error.value.as_of, error.value.feature) == (_DAY, "travel_allowance")


def test_ordinary_mission_does_not_get_the_special_flat_allowance() -> None:
    """A documented-expense agreement pays no flat amount for an ordinary mission."""
    work = load_ccnl("sanita-aran").work_rules
    assert work is not None
    assert _daily_amount(
        _ccnl_trip(), TravelTerms(work.travel_allowance, "health")
    ) == Decimal(0)


def _handler_context(terms: TravelTerms) -> _EventHandlerCtx:
    """Provide policy, dates and terms for a single travel event.

    Returns:
        The inputs the handler reads directly.
    """
    payment = date(2026, 3, 28)
    return cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            ccnl_travel=terms,
            travel_allowance=_RULES,
            tax_year=2026,
            evt_id="travel",
            cp=CompetencePeriod(year=2026, month=3),
            payment_date=payment,
            resolver=bundled_policies(),
            context=PolicyContext(2026, payment),
        ),
    )


def test_handler_keeps_travel_pay_receipts_tfr_and_wage_supplements(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """€48.16 daily plus €32 receipts, then €11 overtime and €7 host pay."""
    terms = _terms(night_allowance=None, tfr_base="travel_hours")
    event = _ccnl_trip()
    issue = CalculationIssue(
        "travel_pay_replaced",
        "Check existing travel pay.",
        CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
    monkeypatch.setattr(handlers, "travel_hours_pay", Mock(return_value=Decimal(5)))
    replaced = Mock(return_value=(issue,))
    receipts = Mock(return_value=(1, Decimal(32)))
    overtime = Mock(return_value=Decimal(11))
    supplement = Mock(return_value=Decimal(7))
    monkeypatch.setattr(handlers, "replaced_pay", replaced)
    monkeypatch.setattr(handlers, "monthly_receipts", receipts)
    monkeypatch.setattr(handlers, "trip_overtime", overtime)
    monkeypatch.setattr(handlers, "host_supplement", supplement)

    effect = _handle_travel_allowance(event, _handler_context(terms))

    replaced.assert_called_once_with(event, terms)
    receipts.assert_called_once_with(event, terms, Decimal("48.16"))
    overtime.assert_called_once_with(event, terms, Decimal("80.16"))
    supplement.assert_called_once_with(event, terms, Decimal("48.16"))
    assert effect.issues == [issue]
    (item,) = effect.items
    assert item.amount == Decimal("98.16")
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal("19.68"),
        Decimal("19.68"),
        Decimal(10),
    )
    (decision,) = effect.decisions
    assert (decision.inputs["receipt_days"], decision.inputs["daily_refund"]) == (
        "1",
        Decimal(32),
    )
