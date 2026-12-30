"""The public agreement has no statutory Sunday quota.

For Sanita' Professionisti, the old April 2027 quota was 2,174.27 / 26
= 83.63. All Saints in November 2026 already paid zero under the prior
bundle: it was not one of the statutory day codes. Both now pay zero.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.regime.models import EmploymentSector

from .test_services import _decisions, _limited, _quota, _run


@pytest.mark.parametrize("day", [date(2026, 11, 1), date(2027, 4, 25)])
def test_public_monthly_worker_has_no_sunday_quota(day: date) -> None:
    """Neither the excluded statutory date nor All Saints posts extra pay."""
    result = _run(
        ("sanita-aran", "PROFESSIONISTI"),
        day.year,
        day.month,
        sector=EmploymentSector.PUBLIC,
    )

    assert _quota(result) == Decimal(0)
    assert _decisions(result) == []
    assert not _limited(result)
