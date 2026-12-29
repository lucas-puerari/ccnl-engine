"""Commercio Confcommercio art. 225 c. 4, a pay beyond the 13th already had.

"Non hanno diritto alla quattordicesima mensilità tutti i lavoratori che alla
data dell'entrata in vigore del presente contratto già percepiscono mensilità
di retribuzione oltre la tredicesima mensilità"; a lower pay leaves "la
differenza" (2026 text, PDF p. 233).

June 2026, level IV with two scatti: a 14th of 1,823.00; 600 already received
leave 1,223.00, 2,000 nothing.  Not stated, the 14th is whole and the run says
so without stopping; a worker hired after the entry of the contract (art. 261,
PDF p. 251: 1 April 2023) had no such pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_RUN = PayrollRun.fourteenth(2026, 6)
_CODE = "prior_extra_month_unknown"


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("received", "gross"),
    [("0", "1823.00"), ("600", "1223.00"), ("2000", "0")],
    ids=["none", "600", "2000"],
)
def test_the_fourteenth_pays_the_difference(received: str, gross: str) -> None:
    """The whole 14th, the difference, or nothing."""
    result = commercio_run(
        month=6, run=_RUN, prior_extra_month_amount=Decimal(received)
    )

    assert result.period_gross == Decimal(gross)
    assert _CODE not in {i.code for i in result.issues}


@pytest.mark.census("commercio-confcommercio")
def test_an_unstated_amount_is_a_notice() -> None:
    """The 14th is paid whole and the notice does not block the payroll."""
    result = commercio_run(month=6, run=_RUN)
    (issue,) = [i for i in result.issues if i.code == _CODE]

    assert result.period_gross == Decimal("1823.00")
    assert issue.blocks is False


@pytest.mark.census("commercio-confcommercio")
def test_a_later_hire_had_no_such_pay() -> None:
    """Hired after 1 April 2023: no notice."""
    period = EmploymentPeriod(date(2023, 4, 2), None)
    result = commercio_run(month=6, run=_RUN, employment_period=period)

    assert _CODE not in {i.code for i in result.issues}
