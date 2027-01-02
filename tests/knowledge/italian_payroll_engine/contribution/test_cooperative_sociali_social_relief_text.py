"""Type-B social cooperatives: the contributions of L. 381/1991 art. 4.

Printed in the CCNL (p. 248).  C. 3: on the pay of a disadvantaged person the
"aliquote complessive della contribuzione" are "ridotte a zero".  C. 3-bis: for
the detained they are cut by the share of a ministerial decree, 95% (D.M.
148/2014), which leaves out the 0.30% of L. 845/1978 (INPS circ. 27/2019).

C1 with one scatto, 1,563.80: the INPS base is 1,564.00, its 0.30% 4.69.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import PeriodResult
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("cooperative-sociali")


def _run(**facts: bool) -> PeriodResult:
    return commercio_run(
        ccnl_id="cooperative-sociali",
        level_code="C1",
        employment_period=EmploymentPeriod(date(2023, 9, 1)),
        **facts,
    )


def _share(amount: Decimal) -> Decimal:
    return (amount * Decimal("0.95")).quantize(Decimal("0.01"), ROUND_HALF_UP)


def test_the_disadvantaged_owe_nothing_and_the_detained_five_percent() -> None:
    """Both shares at zero, or less 95% of them."""
    plain = _run().contribution_breakdown
    zero = _run(type_b_disadvantaged=True).contribution_breakdown
    detained = _run(type_b_detainee=True).contribution_breakdown
    employer_cut = _share(plain.employer - Decimal("4.69"))

    assert plain.employee > 0
    assert (zero.employee, zero.employer) == (0, 0)
    assert detained.employee == plain.employee - _share(plain.employee)
    assert detained.employer == plain.employer - employer_cut
