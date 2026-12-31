"""Signed ABI coordinated CCNL, art. 41 cc. 3-4, PDF p. 112.

Either party can end probation without notice. A worker ending it on 10 March
receives pay until 10 March; an employer ending it owes pay until month-end.
The latter wage continuation is not computed by the notice decision.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import DismissalGround
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("level", "years", "months", "days"),
    [
        ("QD1", 4, 5, 0),
        ("QD1", 7, 6, 0),
        ("QD2", 11, 7, 0),
        ("QD4", 16, 8, 0),
        ("3A1", 4, 3, 0),
        ("3A1", 7, 4, 0),
        ("3A4", 11, 5, 0),
        ("3A4", 16, 6, 0),
        ("1e2A", 4, 2, 0),
        ("1e2A", 7, 2, 8),
        ("1e2A", 11, 3, 0),
        ("1e2A", 16, 4, 0),
    ],
)
def test_employer_notice_by_area_and_service(
    level: str, years: int, months: int, days: int
) -> None:
    """Signed art. 86 c and annex 6 point 3, PDF p. 304, calendar months."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(
        level,
        TerminationCause.DISMISSAL,
        years * 12,
        WorkerCategory.QUADRO if level.startswith("QD") else WorkerCategory.IMPIEGATO,
        ground=DismissalGround.JUSTIFIED_REASON,
    )
    assert band is not None
    assert (band.months, band.days) == (months, days)


@pytest.mark.parametrize("level", ["QD1", "3A1", "1e2A"])
def test_one_calendar_month_of_resignation_notice(level: str) -> None:
    """Art. 88 c. 1, signed p. 217: one month for each area, zero days."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, TerminationCause.RESIGNATION, 48)
    assert band is not None
    assert band.months == 1
    assert band.days == 0


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_no_notice_on_end_during_probation(cause: TerminationCause) -> None:
    """Art. 41 c. 3: both causes owe zero notice in probation."""
    result = terminate(
        Leaver("bancari-abi", "3A1", date(2026, 3, 1), WorkerCategory.IMPIEGATO),
        date(2026, 3, 10),
        cause,
        probation_until=date(2026, 5, 31),
    )
    assert decision(result, "notice_not_owed_in_probation").amount == 0


def test_employer_probation_exit_pays_the_whole_month() -> None:
    """Art. 41 c. 4, signed p. 112: 3A1 March 2026 is EUR 2,742.34.

    Twenty-two payable weekdays at EUR 99.03 give only EUR 2,178.67;
    the employer owes the monthly wage through March 31, not 22/27.692 days.
    """
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            date(2026, 3, 10),
            TerminationCause.DISMISSAL,
            probation_until=date(2026, 5, 31),
        ),
    )
    assert amounts(result, "base_salary") == [Decimal("2742.34")]


@pytest.mark.parametrize(
    ("roles", "issue"),
    [
        (frozenset(), "probation_duties_unknown"),
        (frozenset({"integration_2019"}), "probation_exit_unknown"),
    ],
)
def test_unified_area_probation_limit_depends_on_stated_duties(
    roles: frozenset[str], issue: str
) -> None:
    """After day 30 the exit still needs a certified end for month-end pay."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="1e2A",
        roles=roles,
        employment_period=EmploymentPeriod(
            date(2026, 2, 1), date(2026, 3, 10), TerminationCause.DISMISSAL
        ),
    )
    assert [
        item.code for item in result.issues if item.code.startswith("probation_")
    ] == [issue]
    assert amounts(result, "base_salary")[0] < Decimal("2479.45")


def test_employer_ending_resignation_notice_pays_the_remainder() -> None:
    """Art. 88 c. 2, signed p. 217: pay through the notice expiry.

    From 2 March to 1 April is 31 days; 20 March through 1 April is 13.
    At 3A1, 2,742.34 x 13 / 12 x 13 / 31 = 1,245.85.
    """
    worker = Leaver("bancari-abi", "3A1", date(2024, 1, 1), WorkerCategory.IMPIEGATO)
    result = terminate(
        worker,
        date(2026, 3, 1),
        TerminationCause.RESIGNATION,
        ended=date(2026, 3, 19),
        early_end=True,
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal("1245.85")]
    worked = terminate(
        worker,
        date(2026, 3, 1),
        TerminationCause.RESIGNATION,
        ended=date(2026, 3, 19),
        early_end=False,
    )
    assert not [
        item for item in worked.pay_items if item.kind == "notice_indemnity_item"
    ]


@pytest.mark.parametrize(
    ("day", "until", "reason", "pay"),
    [
        (2, None, "sickness_probation_unknown", "89.54"),
        (3, None, "sickness_probation_extension_unknown", "89.54"),
        (2, date(2026, 3, 2), "sickness_episode_paid", "0.00"),
        (3, date(2026, 3, 2), "sickness_episode_paid", "89.54"),
    ],
)
def test_unified_area_probation_sickness_boundary(
    day: int, until: date | None, reason: str, pay: str
) -> None:
    """The certified 30th day pays zero; the day after pays 2479.45 / 204.92 x 7.4."""
    sick = date(2026, 3, day)
    result = commercio_run(
        SicknessEpisode("P", sick, sick),
        ccnl_id="bancari-abi",
        level_code="1e2A",
        employment_period=EmploymentPeriod(
            date(2026, 2, 1), None, probation_until=until
        ),
    )
    (treatment,) = [item for item in result.decisions if item.capability == "sickness"]
    assert (treatment.reason_code, treatment.amount) == (reason, Decimal(pay))
