"""Ristorazione collettiva: the fractions of month are cumulated.

CCNL of 8 February 2018: art. 135 c. 9 (ferie) and art. 114 c. 13 (permits) sum
the days of the partial months of the year, one rateo for every thirty and one
for a residue of fifteen or more.  Hired on 22 January and ended on 10 February
2026: 10 + 10 = 20 days, one rateo: 26 / 12 days of ferie and 32 / 12 hours of
the ex festivita.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    _employment,
    year,
)
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")


@pytest.mark.parametrize(
    ("bucket", "twelfths"),
    [(LeaveBucket.FERIE, 26), (LeaveBucket.EX_FESTIVITA, 32)],
    ids=["ferie", "permits"],
)
def test_two_fractions_of_ten_days_make_one_rateo(
    bucket: LeaveBucket, twelfths: int
) -> None:
    """One twelfth of the year's entitlement for the twenty summed days."""
    period = EmploymentPeriod(date(2026, 1, 22), date(2026, 2, 10))
    employment = _employment(CATERING, "4", WorkerCategory.IMPIEGATO, period)
    result = PayrollEngine.bundled().calculate_competence_year(year(employment))

    balance = result.period_results[-1].closing_state.accrual.leave.balance(
        bucket, 2026
    )
    assert balance.accrued_twelfths == Decimal(twelfths)
