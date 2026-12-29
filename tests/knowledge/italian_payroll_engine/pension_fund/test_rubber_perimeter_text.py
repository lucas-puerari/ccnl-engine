"""Signed rubber pension and apprenticeship clauses, PDF pp. 12-13 and 21."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
_ID = "gomma-plastica-federazione-gomma-plastica"
_FUND = ("FONDOGOMMAPLASTICA", "0.0156")


def test_worker_share_and_application_month() -> None:
    """Regular EUR 2,204.08 pay yields EUR 34.38 per party in May."""
    # The caller supplies membership only in contribution months. The fund
    # enrolment date separately determines the once-only joining fee.
    joined = date(2026, 4, 1)
    before = Employment(
        ccnl_id=_ID,
        level_code="D",
        seniority=new_hire(),
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        pension_fund=NoPensionFund(),
    )
    march = regular_period(year=2026, month=3, employment=before)
    assert not any(i.item_id.startswith("pension_fund_") for i in march.pay_items)
    assert posted(member_run(_ID, "D", _FUND, 4, joined)) == shares(
        "39.38", "39.38", "3.94"
    )
    assert posted(member_run(_ID, "D", _FUND, 5, joined)) == shares(
        "34.38", "34.38", "3.44"
    )


@pytest.mark.parametrize(
    ("share", "expected"),
    [("1", "152.25"), ("0.33", "50.24"), ("0.50", "76.13"), ("0.75", "114.19")],
)
def test_worker_selected_tfr_share(share: str, expected: str) -> None:
    """An earlier first hire selects a share; a later first hire remits all."""
    member = Employment(
        ccnl_id=_ID,
        level_code="D",
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        pension_fund=PensionFundEnrolment(
            _FUND[0],
            Decimal(_FUND[1]),
            tfr_to_fund=True,
            enrolled_on=date(2026, 3, 10),
            tfr_share=Decimal(share),
        ),
    )
    result = regular_period(year=2026, month=5, employment=member)
    assert Decimal(expected) in [
        item.amount for item in result.pay_items if item.item_id.startswith("tfr_")
    ]


def test_trial_counts_toward_service_after_confirmation() -> None:
    """The two-year clock begins at hire, not after the two-month trial."""
    worker = Employment(
        ccnl_id=_ID,
        level_code="D",
        seniority=SeniorityFact.since(
            date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(
            date(2024, 1, 1), probation_until=date(2024, 2, 29)
        ),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(year=2026, month=2, employment=worker)
    assert Decimal("16.53") in [item.amount for item in result.pay_items]
