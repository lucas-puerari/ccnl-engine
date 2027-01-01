"""Ordering checks for computed TFR settlements."""

from __future__ import annotations

from datetime import date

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


def test_computed_settlement_on_penultimate_payment_is_rejected() -> None:
    """The immediately following payment also adds a quota to the settlement."""
    plan = year(commercio_l4())
    payments = prepare_year(plan, bundled_repository()).payments[:2]
    plan = plan.with_events(1, TerminationTFREvent(date(2026, 1, 31)))

    with pytest.raises(InvalidInputError):
        _check_settlement_last(plan, payments)
