"""2023 replacement p. 19: outgoing contractor owes no notice indemnity.

The succeeding employer keeps the EUR 40 personal element provided by the
caller. The 2024 agreement's one-off ended with September 2025.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_contract_change_has_no_outgoing_notice_and_retains_personal_pay() -> None:
    """The new April minimum EUR 1,468.88 plus EUR 40 is EUR 1,508.88.

    This is not a dismissal with statutory notice indemnity: the caller
    states CONTRACTOR_CHANGE and does not request NoticeIndemnityEvent.
    """
    prior = commercio_run(
        month=3,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2025, 1, 1),
            date(2026, 3, 31),
            TerminationCause.DISMISSAL,
            naspi_case=NaspiCase.CONTRACTOR_CHANGE,
        ),
    )
    assert (
        sum(
            (item.amount for item in prior.pay_items if "notice" in item.item_id),
            Decimal(0),
        )
        == 0
    )
    next_employer = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 4, 1)),
        individual_elements=(
            IndividualElement(code="assegno_ad_personam", monthly=Decimal(40)),
        ),
    )
    assert next_employer.period_gross == Decimal("1508.88")
