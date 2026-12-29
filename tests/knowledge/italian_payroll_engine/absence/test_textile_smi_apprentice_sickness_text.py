"""Art. 62 D, renewal p. 20: sickness of an apprentice.

A first three-day illness is entirely in the employer-paid waiting period.
At level 3 the qualifying apprentice in year one earns 60% of EUR 1,853.17,
EUR 1,111.90. One sick day is 1,111.90 / 26 = EUR 42.7654;
three days are EUR 128.30. INPS has no indemnity in the first three days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")


def test_first_apprentice_illness_gets_the_workers_employer_waiting_pay() -> None:
    """The employer covers all three waiting days, not zero for apprentices."""
    result = commercio_run(
        sickness_episode("s", date(2026, 3, 9), date(2026, 3, 11)),
        month=3,
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact(
            months=0,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
        ),
        contract_type=Apprentice(months_elapsed=0, track="qualifica_diploma"),
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_crnz")]
    assert paid == [Decimal("128.30")]


def test_sickness_in_probation_has_no_employer_waiting_pay() -> None:
    """Art. 62 D, renewal p. 20: no contractual treatment during probation."""
    result = commercio_run(
        sickness_episode("s", date(2026, 3, 9), date(2026, 3, 11)),
        month=3,
        ccnl_id="tessile-smi",
        level_code="3",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1), probation_until=date(2026, 3, 31)
        ),
    )
    assert not [i for i in result.pay_items if i.item_id.endswith(("_crnz", "_intg"))]
