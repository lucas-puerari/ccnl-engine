"""The average shift premiums of the tredicesima, in the chains of a run."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_unimatica_shift_premiums_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent


def test_the_runs_that_pay_it() -> None:
    """On the text of the clauses, whole runs."""
    text.test_the_thirteenth_holds_the_average_of_the_year(IMPIEGATO)
    text.test_the_end_of_the_employment_pays_the_twelfths()
    text.test_a_month_of_work_pays_the_shifts_as_such()
    text.test_a_holiday_on_a_sunday_holds_the_average()
    text.test_the_residual_leave_holds_the_average()
    text.test_the_notice_holds_the_average(IMPIEGATO, "3732.35", "310.96")


@pytest.mark.parametrize(
    ("away", "more"), [*zip(text.AWAY, ("191.36", "185.48", "191.36"), strict=True)]
)
def test_an_absence_pays_it(away: WorkEvent, more: str) -> None:
    """The sickness, the injury and the maternity, with their TFR."""
    text.test_an_absence_is_paid_on_the_average(away, more, IMPIEGATO)


@pytest.mark.parametrize(("away", "paid"), text.FIVE_DAYS)
def test_five_days_away_enter_the_tfr_once(away: WorkEvent, paid: str) -> None:
    """260 a month: 60.00 more in the base of the five absences."""
    text.test_the_days_away_enter_the_tfr_base_once(away, paid, IMPIEGATO)
