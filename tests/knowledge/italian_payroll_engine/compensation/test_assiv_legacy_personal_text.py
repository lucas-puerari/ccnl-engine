"""2013 pp. 41 and 76: legacy personal pay is stated by the employer.

A worker present on 31 December 1995 may keep at most EUR 20.66 as the
converted third element. Art. 31 preserves the actual classification gap,
which cannot be inferred without the old classification and pay slips.
The level 4 minimum in April 2026 is EUR 1,468.88; the comparison cancels
identical seniority steps on both sides.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("code", "amount"),
    [("terzo_elemento", "20.66"), ("assegno_ad_personam", "40.00")],
    ids=["third-element", "classification-gap"],
)
def test_a_declared_legacy_element_enters_normal_and_extra_pay(
    code: str, amount: str
) -> None:
    """The known monthly element enters the month and a whole thirteenth."""
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(1995, 1, 1)),
    }
    element = IndividualElement(code=code, monthly=Decimal(amount))
    for run in (PayrollRun.regular(2026, 4), PayrollRun.thirteenth(2026, 12)):
        plain = commercio_run(run=run, month=run.month, **fields)  # type: ignore[arg-type]
        paid = commercio_run(
            run=run,
            month=run.month,
            individual_elements=(element,),
            **fields,  # type: ignore[arg-type]
        )
        assert paid.period_gross - plain.period_gross == Decimal(amount)
