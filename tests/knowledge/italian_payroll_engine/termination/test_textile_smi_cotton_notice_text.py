"""Chapter VIII, signed 2022 PDF p. 171: cotton spinning assistant notice.

The coadiutore di assistenti di filatura has one calendar month of notice
on both dismissal and resignation. Level 3 national pay in March 2026 is
EUR 1,853.17 (renewal p. 37). One month in lieu includes one twelfth of
its thirteenth: 1,853.17 x 13 / 12 = EUR 2,007.60. The general level 3
notice is not this occupation's rule.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_spinning_assistant_one_month_notice(cause: TerminationCause) -> None:
    """The role has a month, not thirty days, whichever party gives notice."""
    ended = date(2026, 3, 31)
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        roles=frozenset({"cotton_spinning_assistant"}),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        employment_period=EmploymentPeriod(date(2026, 1, 1), ended, cause, False),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    rules = load_ccnl("tessile-smi").work_rules
    assert rules is not None
    assert rules.notice is not None
    band = rules.notice.band(
        "3", cause, 2, roles=frozenset({"cotton_spinning_assistant"}), received_on=ended
    )
    assert band is not None
    assert (band.months, band.days) == (1, 0)
    result = regular_period(
        employment=employment,
        year=2026,
        month=3,
        events=(
            NoticeIndemnityEvent(
                ended, withheld_from_worker=cause is TerminationCause.RESIGNATION
            ),
        ),
    )
    reason = (
        "notice_withheld_from_worker"
        if cause is TerminationCause.RESIGNATION
        else "notice_indemnity_due"
    )
    assert [d.amount for d in result.decisions if d.reason_code == reason] == [
        Decimal("2007.60")
    ]
