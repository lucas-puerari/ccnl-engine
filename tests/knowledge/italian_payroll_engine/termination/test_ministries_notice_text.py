"""Funzioni Centrali: notice bands, fixed-term notice and probation."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_LEVEL = "ASSISTENTI"
_DISMISSAL = TerminationCause.DISMISSAL
_RESIGNATION = TerminationCause.RESIGNATION


@pytest.mark.parametrize(
    ("hire", "duration", "amount"),
    [
        pytest.param(date(2021, 3, 10), 2, "3974.88", id="five-years"),
        pytest.param(date(2020, 3, 10), 3, "5962.32", id="six-years"),
        pytest.param(date(2016, 3, 10), 3, "5962.32", id="ten-years"),
        pytest.param(date(2016, 2, 10), 4, "7949.76", id="over-ten-years"),
    ],
)
def test_dismissal_notice_by_service(hire: date, duration: int, amount: str) -> None:
    """c209278 art. 28 p. 44: two, three or four x EUR 1987.44 (1834.56 x 13/12)."""
    end = date(2026, 3, 10)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        employment_period=EmploymentPeriod(hire, end, _DISMISSAL, False),
    )
    due = next(d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(duration)
    assert due.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("cause", "key", "days", "amount"),
    [
        pytest.param(_DISMISSAL, "notice_days", 3, "198.74", id="dismissal"),
        pytest.param(_RESIGNATION, "unworked_days", 2, "122.30", id="resignation"),
    ],
)
def test_fixed_term_notice_per_fifteen_contracted_days(
    cause: TerminationCause, key: str, days: int, amount: str
) -> None:
    """c246097 art. 30(4) pp. 45-46: 45/15 = 3 days; resignation rounds up to 2.

    September employer debt: 1834.56 x 13/12 / 30 x 3 = 198.74.
    Worker debt: 1834.56 / 30 x 2 = 122.30 instead of 132.50 with the share.
    """
    start, end, term = date(2026, 8, 1), date(2026, 9, 10), date(2026, 9, 14)
    result = commercio_run(
        NoticeIndemnityEvent(end, withheld_from_worker=cause is _RESIGNATION),
        month=9,
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        contract_type=FixedTerm(term_ends_on=term),
        employment_period=EmploymentPeriod(start, end, cause, False),
    )
    reason = (
        "notice_indemnity_due" if cause is _DISMISSAL else "notice_withheld_from_worker"
    )
    due = next(d for d in result.decisions if d.reason_code == reason)
    assert due.inputs[key] == str(days)
    assert due.amount == Decimal(amount)


def test_exit_after_half_of_probation_owes_no_notice() -> None:
    """c209278 art. 12(6) p. 22: after the midpoint, no notice and no payment."""
    end = date(2026, 3, 10)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        employment_period=EmploymentPeriod(
            date(2026, 2, 1), end, _DISMISSAL, False, probation_until=date(2026, 3, 31)
        ),
    )
    due = next(
        d for d in result.decisions if d.reason_code == "notice_not_owed_in_probation"
    )
    assert due.amount == 0
