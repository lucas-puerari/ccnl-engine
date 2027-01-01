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
    with pytest.raises(InvalidInputError, match="a run is paid once") as caught:
        check_closed_payments((moved,), opening)
    assert caught.value.feature == "accrual_state"


def test_an_unchanged_closed_run_does_not_end_the_check() -> None:
    """Both closed: January as paid, February moved, which is refused."""
    january, february = prepare_year(
        year(commercio_l4()), bundled_repository()
    ).payments[:2]
    opening = fresh_tax_year(2026)
    opening = replace(
        opening,
        cash=replace(opening.cash, payments=(january.payment, february.payment)),
        accrual=replace(
            opening.accrual,
            competence_runs=(january.payment.run_id, february.payment.run_id),
        ),
    )
    moved = replace(
        february,
        payment=replace(february.payment, payment_date=date(2026, 2, 1)),
    )

    with pytest.raises(InvalidInputError):
        check_closed_payments((january, moved), opening)


def test_a_run_closed_in_an_earlier_tax_year_does_not_end_the_check() -> None:
    """In a 2027 state, January paid in 2026 is passed; February in 2027 is not."""
    january, february = prepare_year(
        year(commercio_l4()), bundled_repository()
    ).payments[:2]
    later = replace(
        february,
        payment=replace(february.payment, payment_date=date(2027, 2, 26)),
    )
    opening = fresh_tax_year(2027)
    opening = replace(
        opening,
        accrual=replace(
            opening.accrual,
            competence_runs=(january.payment.run_id, later.payment.run_id),
        ),
    )

    check_closed_payments((january,), opening)
    with pytest.raises(InvalidInputError):
        check_closed_payments((january, later), opening)
