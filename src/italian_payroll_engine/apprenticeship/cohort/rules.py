"""Select a dual apprentice's percentage track by the date of signature."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.inputs import Apprentice

_DUAL = frozenset({
    ApprenticeshipProgramme.FIRST_LEVEL,
    ApprenticeshipProgramme.THIRD_LEVEL,
})


def dual_cohort(
    ccnl: CCNL, level: Level, apprentice: Apprentice, hired_on: date | None
) -> Apprentice:
    """Select an old percentage track, rejecting a named track of the other cohort.

    Returns:
        The apprentice with the old track named where applicable.

    Raises:
        MissingRequiredFactError: A dated percentage cohort needs a start date.
        InvalidInputError: An explicitly named track is from the other cohort.
    """
    if apprentice.programme not in _DUAL:
        return apprentice
    older = [
        track
        for track in ccnl.apprenticeship
        if isinstance(track, ApprenticeshipPercentage)
        and track.programme is apprentice.programme
        and track.signed_before is not None
        and level.code in track.destination_levels
    ]
    if len(older) != 1:
        return apprentice
    previous = older[0]
    if hired_on is None:
        msg = "the dual apprentice cohort needs the contract start date"
        raise MissingRequiredFactError(
            msg,
            feature="apprenticeship",
            ruleset=ccnl.meta.ccnl_id,
            remediation="State Employment.employment_period.",
        )
    before = previous.signed_before is not None and hired_on < previous.signed_before
    if apprentice.track is None and before:
        return replace(apprentice, track=previous.name)
    if apprentice.track is not None and (
        (before and apprentice.track != previous.name)
        or (not before and apprentice.track == previous.name)
    ):
        msg = "the named apprentice track belongs to another cohort"
        raise InvalidInputError(
            msg,
            field="Apprentice.track",
            feature="apprenticeship",
        )
    return apprentice
