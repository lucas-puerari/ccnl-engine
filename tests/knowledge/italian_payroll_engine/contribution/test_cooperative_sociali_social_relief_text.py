"""Type-B social cooperatives: the contributions of L. 381/1991 art. 4.

Printed in the CCNL (p. 248).  C. 3: on the pay of a disadvantaged person the
"aliquote complessive della contribuzione" are "ridotte a zero".  C. 3-bis: for
the detained they are cut by the share of a ministerial decree, 95% (D.M.
148/2014), which leaves out the 0.30% of L. 845/1978 (INPS circ. 27/2019).

C1 with one scatto, 1,563.80: the INPS base is 1,564.00, its 0.30% 4.69.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("cooperative-sociali")


def _run(*, disadvantaged: bool = False, detainee: bool = False) -> PeriodResult:
    return commercio_run(
        ccnl_id="cooperative-sociali",
        level_code="C1",
        employment_period=EmploymentPeriod(date(2023, 9, 1)),
        type_b_disadvantaged=disadvantaged,
        type_b_detainee=detainee,
    )


def test_the_disadvantaged_owe_nothing_and_the_detained_five_percent() -> None:
    """Both shares at zero, or less 95% of them.

    On 1,564: the worker 143.73 + 8.86 = 152.59, less 144.96, 7.63.  The firm
    372.39 + 98.59 = 470.98; less 95% of all but the 0.30% (4.69), 28.00.
    """
    zero = _run(disadvantaged=True).contribution_breakdown
    detained = _run(detainee=True).contribution_breakdown

    assert _run().contribution_breakdown.employee == Decimal("152.59")
    assert (zero.employee, zero.employer) == (Decimal(0), Decimal(0))
    assert (detained.employee, detained.employer) == (
        Decimal("7.63"),
        Decimal("28.00"),
    )
