"""AFAM leave paid at the end: 2005 art. 9 cc. 1, 13 pp. 8-9, 2010 art. 10 c. 6 p. 7.

A new hire accrues 30 / 12 days in March 2026 (art. 9 c. 3).  The day is a
thirtieth of the normal monthly pay (declared reading, as in the school):

- operator: (1,523.83 + 115.90) x 2.5 / 30 = 136.64;
- teacher in the probation: (2,523.41 + 231.28) x 2.5 / 30 = 229.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("afam-aran")


def _cashout(
    level: str, eligible: bool | None, probation: date | None = None
) -> tuple[Decimal, bool]:
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code=level,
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
    ("eligible", "paid", "issue"),
    [(True, "136.64", False), (False, "0", True), (None, "0", True)],
    ids=["service-needs", "refused", "unknown"],
)
def test_leave_not_taken_for_service_needs_is_paid(
    eligible: bool | None, paid: str, issue: bool
) -> None:
    """Art. 9 c. 13 p. 9: "non siano state fruite per esigenze di servizio"."""
    assert _cashout("OPERATORE", eligible) == (Decimal(paid), issue)


def test_teacher_leaving_in_the_probation_is_paid_the_leave() -> None:
    """Art. 10 c. 6 p. 7: "giornate di ferie maturate e non godute"."""
    assert _cashout("DOCENTE_PRIMA_FASCIA", True, date(2026, 10, 31)) == (
        Decimal("229.56"),
        False,
    )
