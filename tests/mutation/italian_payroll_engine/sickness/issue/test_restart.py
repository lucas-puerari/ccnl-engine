"""The notices on the INPS days of a year after one whose days had run out."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.day.annual.rules import JobState
from italian_payroll_engine.sickness.issue.restart.rules import restart_issues
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

_EPISODE = SicknessEpisode("a", date(2025, 5, 1), date(2026, 3, 31))
_CONDITION = (
    "sickness episode 'a': INPS ran out of its 180 days before 31 December and "
    "pays from 1 January only while the job goes on with a pay, even a small "
    "one, borne by the employer (INPS circ. 145/1993 point 6); "
)


def _pay(*states: JobState | None) -> EpisodePay:
    segments = tuple(SimpleNamespace(restart=s) for s in states)
    return cast(
        "EpisodePay", SimpleNamespace(segments=segments, inps=Decimal("1013.84"))
    )


def _rules() -> SickPayRules:
    inps = bundled_repository().load_sick_pay_rates()
    return cast("SickPayRules", SimpleNamespace(inps=inps))


@pytest.mark.parametrize(
    ("state", "code", "end"),
    [
        (
            JobState.SUSPENDED,
            "sickness_inps_new_year_suspended",
            (
                "the comporto had ended, so no INPS share is paid; missing fact: "
                "whether the job is suspended without pay and since when, or the "
                "employer still bears a pay (ask INPS)"
            ),
        ),
        (
            JobState.UNPAID,
            "sickness_inps_new_year_unpaid",
            (
                "the job goes on within the comporto and the CCNL pays nothing: the "
                "INPS share of 1013.84 is computed, and is 0.00 if INPS asks for a "
                "pay of the sick days"
            ),
        ),
    ],
)
def test_the_state_of_the_job_blocks_the_restart(
    state: JobState, code: str, end: str
) -> None:
    """A provisional blocker with both readings and the circular."""
    (issue,) = restart_issues(_EPISODE, _pay(None, state), _rules())

    assert (issue.code, issue.message) == (code, _CONDITION + end)
    assert (issue.status, issue.cause) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
    )
    assert issue.blocks
    assert issue.capability == "sickness"
    assert issue.source is not None
    assert issue.source.source_document.document_id == "inps-circolare-145-1993"


def test_the_suspension_comes_first_and_needs_no_rules() -> None:
    """One notice a run, without a source when there are no rules."""
    (issue,) = restart_issues(_EPISODE, _pay(JobState.UNPAID, JobState.SUSPENDED), None)

    assert issue.code == "sickness_inps_new_year_suspended"
    assert issue.source is None


@pytest.mark.parametrize("states", [(), (None,), (JobState.PAID, None)])
def test_a_paid_job_or_an_automatic_restart_has_no_notice(
    states: tuple[JobState | None, ...],
) -> None:
    """The employer bears a pay, or the days had not run out."""
    assert restart_issues(_EPISODE, _pay(*states), _rules()) == ()
