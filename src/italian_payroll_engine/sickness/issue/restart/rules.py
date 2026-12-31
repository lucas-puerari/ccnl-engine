"""Notices on the INPS days of a year after one whose days had run out."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.day.annual.rules import JobState

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

__all__ = ["RESTART_SUSPENDED", "RESTART_UNPAID", "restart_issues"]

CAPABILITY = "sickness"
#: The comporto had ended on 1 January: INPS pays nothing.
RESTART_SUSPENDED = "sickness_inps_new_year_suspended"
#: The job went on within the comporto, with nothing paid by the employer.
RESTART_UNPAID = "sickness_inps_new_year_unpaid"
_CONDITION = (
    "INPS ran out of its 180 days before 31 December and pays from 1 January "
    "only while the job goes on with a pay, even a small one, borne by the "
    "employer (INPS circ. 145/1993 point 6)"
)


def restart_issues(
    episode: SicknessEpisode, pay: EpisodePay, rules: SickPayRules | None
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a restart the state of the job leaves open.

    Returns:
        A provisional issue when the comporto had ended on 1 January, or the
        employer paid nothing within it; nothing otherwise.
    """
    found = None if rules is None else rules.inps.annual_max_provenance
    states = {segment.restart for segment in pay.segments}
    name = f"sickness episode '{episode.episode_id}'"
    if JobState.SUSPENDED in states:
        code = RESTART_SUSPENDED
        message = (
            f"{name}: {_CONDITION}; the comporto had ended, so no INPS share is "
            "paid; missing fact: whether the job is suspended without pay and "
            "since when, or the employer still bears a pay (ask INPS)"
        )
    elif JobState.UNPAID in states:
        code = RESTART_UNPAID
        message = (
            f"{name}: {_CONDITION}; the job goes on within the comporto and the "
            f"CCNL pays nothing: the INPS share of {pay.inps} is computed, and "
            "is 0.00 if INPS asks for a pay of the sick days"
        )
    else:
        return ()
    return (
        CalculationIssue(
            code,
            message,
            CalculationStatus.PROVISIONAL,
            None if found is None else found.location,
            capability=CAPABILITY,
            cause=IssueCause.CONDITION,
        ),
    )
