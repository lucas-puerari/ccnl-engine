"""Opening-state checks for planned payments of closed runs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.year.payment.closed.rules import check_closed_payments
from italian_payroll_engine.year.payment.services import prepare_year
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)


def test_same_payment_of_closed_run_is_allowed() -> None:
    """Replaying the exact payment does not pay the run a second time."""
    planned = prepare_year(year(commercio_l4()), bundled_repository()).payments[0]
    opening = fresh_tax_year(2026)
    opening = replace(
        opening,
        cash=replace(opening.cash, payments=(planned.payment,)),
        accrual=replace(opening.accrual, competence_runs=(planned.payment.run_id,)),
    )
    check_closed_payments((planned,), opening)


def test_changed_payment_date_of_closed_run_is_rejected() -> None:
    """A closed run cannot be paid again on another day in the same year."""
    planned = prepare_year(year(commercio_l4()), bundled_repository()).payments[0]
    opening = fresh_tax_year(2026)
    opening = replace(
        opening,
        cash=replace(opening.cash, payments=(planned.payment,)),
        accrual=replace(opening.accrual, competence_runs=(planned.payment.run_id,)),
    )
    moved = replace(
        planned, payment=replace(planned.payment, payment_date=date(2026, 1, 1))
    )
    with pytest.raises(InvalidInputError):
        check_closed_payments((moved,), opening)
