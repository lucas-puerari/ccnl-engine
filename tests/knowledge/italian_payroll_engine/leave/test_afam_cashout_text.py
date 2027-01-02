"""AFAM leave paid at the end: 2005 art. 9 cc. 1, 13 pp. 8-9, 2010 art. 10 c. 6 p. 7.

Art. 9 c. 3 p. 8: "I dipendenti neo-assunti hanno diritto a 30 giorni
lavorativi di ferie"; on five days a week 26 (c. 5, replaced by 2010 art. 6
p. 5).  C. 6: by twelfths, so the whole March 2026 gives 2.5 or 26 / 12 days.
The day is a thirtieth of the normal monthly pay (declared reading, as in the
school):

- operator, six days: (1,523.83 + 115.90) / 30 x 2.5 = 136.64;
- operator, five days: 1,639.73 / 30 x 26 / 12 = 118.42;
- teacher in the probation, six days: (2,523.41 + 231.28) / 30 x 2.5 = 229.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("afam-aran")


def _cashout(
    level: str,
    eligible: bool | None,
    probation: date | None = None,
    days: int = 6,
) -> tuple[Decimal, bool]:
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code=level,
        full_time_week_days=days,
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.RESIGNATION,
            probation_until=probation,
            leave_cashout_eligible=eligible,
        ),
    )
    paid = sum(
        (
            i.amount
            for i in result.pay_items
            if str(i.item_id).startswith("leave_ferie_")
        ),
        Decimal(0),
    )
    return paid, any(
        i.code == "leave_cashout_eligibility_not_declared" for i in result.issues
    )


@pytest.mark.parametrize(
    ("eligible", "days", "paid", "issue"),
    [
        (True, 6, "136.64", False),
        (True, 5, "118.42", False),
        (False, 6, "0", True),
        (None, 6, "0", True),
    ],
    ids=["service-needs", "five-days", "refused", "unknown"],
)
def test_leave_not_taken_for_service_needs_is_paid(
    eligible: bool | None, days: int, paid: str, issue: bool
) -> None:
    """Art. 9 c. 13 p. 9: "non siano state fruite per esigenze di servizio"."""
    assert _cashout("OPERATORE", eligible, days=days) == (Decimal(paid), issue)


def test_teacher_leaving_in_the_probation_is_paid_the_leave() -> None:
    """Art. 10 c. 6 p. 7: "giornate di ferie maturate e non godute"."""
    assert _cashout("DOCENTE_PRIMA_FASCIA", True, date(2026, 10, 31)) == (
        Decimal("229.56"),
        False,
    )
