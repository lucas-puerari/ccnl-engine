"""A021, signed 18 June 2024: the end of the employment, a fine and the leaves.

PDF pages of the signed text; level 6, 1,217.23 a month, hired on 2 March 2026.

- Art. 23 (p. 29): thirty days of ferie, "tanti dodicesimi del periodo di ferie,
  quanti sono i mesi di servizio prestati nell'anno"; a day is a 26th (art. 31,
  p. 34).  Declared: a fraction above fifteen days is a month, 2.5 days, 117.04.
- Art. 9 (p. 15): who ends the probation has the whole month and the twelfths.
- Arts. 53 and 55 (p. 50): a resignation with a just cause and a death have the
  indemnity of the notice: one month at level 6 for a hire after 7 July 2021
  with less than two years of service (art. 51, pp. 47-48).
- Art. 50 (p. 46): a fine of four hours at most, 1,217.23 / 169 x 4.
- Art. 49 (p. 46): in the leave no pay "né decorre l'anzianità".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")

_CCNL, _HIRED = "impiegati-tecnici-agricoli", date(2026, 3, 2)
_WORKER = Leaver(_CCNL, "6", _HIRED, WorkerCategory.IMPIEGATO)
_STAFF: dict[str, Any] = {
    "ccnl_id": _CCNL,
    "level_code": "6",
    "employment_period": EmploymentPeriod(date(2025, 3, 1), None),
}


def test_an_end_in_the_probation() -> None:
    """The month whole, a twelfth of the ferie and of the two extra months."""
    result = terminate(_WORKER, date(2026, 3, 20), probation_until=date(2026, 5, 1))

    assert amounts(result, "base_salary") == [Decimal("1217.23")]
    assert amounts(result, "leave_ferie") == [Decimal("117.04")]
    assert amounts(result, "extra_month_thirteenth") == [Decimal("101.44")]
    assert amounts(result, "extra_month_fourteenth") == [Decimal("101.44")]
    assert decision(result, "notice_not_owed_in_probation").amount == 0


@pytest.mark.parametrize(
    ("cause", "just_cause"),
    [(TerminationCause.RESIGNATION, True), (TerminationCause.DEATH, False)],
    ids=["just-cause", "death"],
)
def test_the_indemnity_without_notice(
    cause: TerminationCause, *, just_cause: bool
) -> None:
    """A month with the twelfths of the extra months, 1,217.23 x 14 / 12."""
    result = terminate(_WORKER, date(2026, 4, 30), cause, just_cause=just_cause)

    assert decision(result, "notice_indemnity_due").amount == Decimal("1420.10")


def test_a_fine_stops_at_four_hours() -> None:
    """A fine of 50.00."""
    fined = commercio_run(
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(50)), **_STAFF
    )

    assert amounts(fined, "disciplinary_fine") == [Decimal("28.81")]


def test_an_absence_loses_a_26th() -> None:
    """A day of suspension."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 10), Decimal("6.5"), working_days=1, no_pay_due=True
        ),
        **_STAFF,
    )

    assert result.unpaid_absence_deduction == Decimal("46.82")


def test_a_month_of_leave_accrues_nothing() -> None:
    """No pay and no TFR."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(169),
            end_date=date(2026, 3, 31),
            working_days=22,
            no_pay_due=True,
            suspends_accrual=True,
        ),
        **_STAFF,
    )

    assert result.unpaid_absence_deduction == Decimal("1217.23")
    assert tfr_quota(result) == 0
