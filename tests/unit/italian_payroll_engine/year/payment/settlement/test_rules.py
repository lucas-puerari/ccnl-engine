"""Ordering checks for computed TFR settlements."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.year.payment.services import prepare_year
from italian_payroll_engine.year.payment.settlement.rules import _check_settlement_last
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)


@pytest.mark.parametrize(
    "event_date",
    [
        pytest.param(date(2026, 2, 28), id="first-payment"),
        pytest.param(date(2026, 3, 31), id="penultimate-payment"),
    ],
)
def test_early_computed_settlement_points_to_the_last_payment(event_date: date) -> None:
    """The correction points to January, paid after both February and March."""
    plan = year(commercio_l4(), payment_dates={"2026-01-regular": date(2026, 4, 2)})
    payments = prepare_year(plan, bundled_repository()).payments[:3]
    plan = plan.with_events(event_date.month, TerminationTFREvent(event_date))

    with pytest.raises(InvalidInputError) as error:
        _check_settlement_last(plan, payments)

    assert error.value.field == "CompetenceYearPlan.periods"
    assert error.value.feature == "tax_year"
    assert "run '2026-01-regular' is paid after it (2026-04-02)" in str(error.value)
    assert "state the settlement in run '2026-01-regular'" in str(error.value)


@pytest.mark.parametrize(
    "event",
    [
        pytest.param(
            TerminationTFREvent(
                date(2026, 1, 31), amount=Decimal(100), separate_tax_rate=Decimal("0.2")
            ),
            id="stated-before-last-payment",
        ),
        pytest.param(
            TerminationTFREvent(date(2026, 2, 28)), id="computed-on-last-payment"
        ),
    ],
)
def test_only_computed_settlements_must_be_on_the_last_payment(
    event: TerminationTFREvent,
) -> None:
    """A stated amount need not include the quotas from later payments."""
    plan = year(commercio_l4())
    payments = prepare_year(plan, bundled_repository()).payments[:2]
    plan = plan.with_events(event.event_date.month, event)

    _check_settlement_last(plan, payments)
