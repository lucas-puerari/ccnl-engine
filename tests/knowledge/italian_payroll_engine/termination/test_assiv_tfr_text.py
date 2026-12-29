"""2013 art. 141, signed PDF pp. 97-99: post-1990 TFR.

April 2026 level 4: EUR 1,468.88 / 13.5 = EUR 108.81 gross quota.
The statutory INPS minimum base is EUR 1,511.00, above the monthly salary;
the additional IVS deducted from TFR is 0.5% x 1,511.00 = EUR 7.56,
not 0.5% x 1,468.88 = EUR 7.34. Thus EUR 101.25, not EUR 101.47.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _tfr(*events: OvertimeEvent, personal: bool = False) -> Decimal:
    """Return April's TFR at the 2026 level-4 rate.

    Returns:
        The net-of-IVS TFR quota for the month.
    """
    result = commercio_run(
        *events,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        month=4,
        individual_elements=(
            (IndividualElement(code="assegno_ad_personam", monthly=Decimal("20.66")),)
            if personal
            else ()
        ),
    )
    return tfr_quota(result)


def test_ivs_minimum_explains_the_tfr_difference() -> None:
    """108.81 of gross quota less 7.56 of IVS equals EUR 101.25."""
    assert _tfr() == Decimal("101.25")


def test_the_personal_element_enters_and_overtime_stays_out() -> None:
    """Personal pay adds 1.53; overtime only raises the IVS deduction.

    Ten hours at 130% pay EUR 110.38. The IVS base rounds to EUR 1,579;
    0.5% is EUR 7.90 instead of 7.56, leaving 108.81 - 7.90 = 100.91.
    """
    assert _tfr(personal=True) == Decimal("102.78")
    assert _tfr(OvertimeEvent(date(2026, 4, 17), Decimal(10))) == Decimal("100.91")
