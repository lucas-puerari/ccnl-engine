"""Final school ratei under the CCNL 2007 and L. 656/1964."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


@pytest.mark.parametrize(
    ("cause", "disciplinary", "expected"),
    [
        (TerminationCause.DISMISSAL, True, "0.00"),
        (TerminationCause.DISMISSAL, False, "526.40"),
        (TerminationCause.DISMISSAL, None, "526.40"),
        (TerminationCause.RESIGNATION, None, "526.40"),
    ],
)
def test_school_final_ratei(
    cause: TerminationCause, disciplinary: bool | None, expected: str
) -> None:
    """CCNL 2007 art. 80(4-5), PDF pp. 73-74: 2,105.59 x 3/12 = 526.40.

    No ratei on disciplinary dismissal; resignation remains payable
    (L. 656/1964 art. 10, GU 198 of 13 August 1964).
    """
    result = march_run(
        "istruzione-ricerca-aran",
        "DOCENTE_SECONDARIA",
        WorkerCategory.IMPIEGATO,
        period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 3, 31),
            ended_by=cause,
            disciplinary_dismissal=disciplinary,
        ),
    )
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "extra_month_earning"),
        Decimal(0),
    ) == Decimal(expected)
    notices = [
        i for i in result.issues if i.code == "thirteenth_disciplinary_reason_unstated"
    ]
    assert len(notices) == int(
        cause is TerminationCause.DISMISSAL and disciplinary is None
    )
    assert all(not issue.blocks for issue in notices)
