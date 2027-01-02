"""Funzioni Centrali: notice bands, fixed-term notice and probation."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    TerminationCause,
)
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
    ("level", "amount"),
    [
        pytest.param("PII4", "15297.71", id="professional"),
        pytest.param("ISPETTORE_SPECIALISTA", "12833.53", id="inspector"),
    ],
)
def test_notice_of_the_agency_levels(level: str, amount: str) -> None:
    """c209278 art. 28(1)(c) p. 44: four months "in tutti i casi", no level left out.

    c246097 Table 4 p. 67 over 12: 3530.24 x 13/12 x 4 = 15297.71; the inspector
    adds the entity allowance of 204.96: (2772.39 x 13/12 + 204.96) x 4 = 12833.53.
    """
    end = date(2026, 3, 10)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        ccnl_id=_CCNL,
        level_code=level,
        employer=EmployerProfile(
            headcount=Headcount(20), subsector="enac_ansfisa_ansv"
        ),
        employment_period=EmploymentPeriod(date(2016, 2, 10), end, _DISMISSAL, False),
    )
    due = next(d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("cause", "contract"),
    [
        pytest.param(
            TerminationCause.FIXED_TERM_EXPIRY,
            FixedTerm(term_ends_on=date(2026, 3, 10)),
            id="term-expiry",
        ),
        pytest.param(
            TerminationCause.MANDATORY_RETIREMENT, Permanent(), id="retirement"
        ),
    ],
)
def test_automatic_ends_owe_no_notice(
    cause: TerminationCause, contract: FixedTerm | Permanent
) -> None:
    """c84769 art. 54(10) p. 60 and art. 68(2) p. 84: the contract ends by itself."""
    end = date(2026, 3, 10)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        contract_type=contract,
        employment_period=EmploymentPeriod(date(2025, 2, 10), end, cause),
    )
    assert not [i for i in result.issues if i.code == "notice_exemption_missing"]
    assert (
        sum(d.amount or 0 for d in result.decisions if "notice" in d.reason_code) == 0
    )


@pytest.mark.parametrize(
    "period",
    [
        pytest.param(
            EmploymentPeriod(
                date(2016, 2, 10), date(2026, 3, 10), TerminationCause.DEATH
            ),
            id="death",
        ),
        pytest.param(
            EmploymentPeriod(
                date(2016, 2, 10),
                date(2026, 3, 10),
                _DISMISSAL,
                False,
                permanent_incapacity=True,
            ),
            id="incapacity",
        ),
    ],
)
def test_death_and_incapacity_pay_the_whole_notice(period: EmploymentPeriod) -> None:
    """c209278 art. 28(8) p. 45: over ten years, 4 x 1834.56 x 13/12 = 7949.76."""
    result = commercio_run(
        NoticeIndemnityEvent(date(2026, 3, 10)),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        employment_period=period,
    )
    due = next(d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.amount == Decimal("7949.76")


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


@pytest.mark.parametrize(
    ("day", "first", "last"),
    [
        pytest.param(27, "2025-02-01", "2025-03-31", id="old"),
        pytest.param(28, "2025-01-29", "2025-03-28", id="new"),
    ],
)
def test_notice_start_changes_on_28_january(day: int, first: str, last: str) -> None:
    """2016-2018 art. 67(3), p. 83; 2022-2024 art. 28(3), p. 44.

    A 27 January act starts on 1 February; a 28 January act starts on 29 January.
    No 2025 tax tables: settle on exit in January 2026, after both two-month
    periods have elapsed. There is no unworked service and no indemnity.
    """
    end = date(2026, 1, 31)
    result = commercio_run(
        NoticeIndemnityEvent(date(2025, 1, day)),
        month=1,
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        employment_period=EmploymentPeriod(date(2023, 1, 1), end, _DISMISSAL, False),
    )
    (notice,) = [d for d in result.decisions if d.reason_code == "notice_worked"]
    assert (
        notice.inputs["notice_first_day"],
        notice.inputs["notice_last_day"],
        notice.amount,
    ) == (first, last, Decimal(0))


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
