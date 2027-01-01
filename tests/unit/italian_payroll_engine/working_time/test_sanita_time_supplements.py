"""Sanità ARAN: an hourly base with the rateo of the tredicesima; fixed indennità.

CCNL 2019-2021 art. 47 c. 7: the overtime hour divides by 156 "la
retribuzione base mensile [...] comprensiva del rateo di tredicesima
mensilità".  CCNL 2022-2024 art. 67: night 4.00 an hour, holiday 2.55 an
hour, shift 2.07 a day.  Level ASSISTENTI in March 2026: 1913.48 x 13 / 12
/ 156 = 13.2881 an hour.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.working_time.hourly.components.rules import rateo
from italian_payroll_engine.working_time.models import TimeSupplements

pytestmark = pytest.mark.census("sanita-aran")


def test_the_rateo_of_further_payments() -> None:
    """13 payments add a twelfth; none add nothing."""
    parts = (("base_salary", Decimal(1200)),)
    twelfth = TimeSupplements(hourly_base_yearly_payments=13)
    sixth = TimeSupplements(hourly_base_yearly_payments=14)
    assert rateo(parts, twelfth, part_time=False) == (("rateo", Decimal(100)),)
    assert rateo(parts, sixth, part_time=True) == (("rateo", Decimal(200)),)
    assert rateo(parts, TimeSupplements(), part_time=False) == ()
    with_monthly_only = (*parts, ("monthly_only", Decimal(120)))
    assert rateo(
        with_monthly_only, twelfth, part_time=True, excluded=("monthly_only",)
    ) == (("rateo", Decimal(100)),)
