"""Dated completion of a CCNL apprenticeship training track."""

from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.apprenticeship.models import ApprenticeshipUnderClassification
from ccnl_engine.employment.inputs import Apprentice, Permanent
from ccnl_engine.errors import MissingRequiredFactError

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.models import Level


def _add_months(start: date, months: int) -> date:
    year, month = divmod(start.year * 12 + start.month - 1 + months, 12)
    return date(year, month + 1, min(start.day, monthrange(year, month + 1)[1]))


def completed_contract(
    ccnl: CCNL,
    level: Level,
    apprentice: Apprentice,
    competence: date,
    hired_on: date | None,
) -> Apprentice | Permanent:
    """Use qualified pay after training, rejecting an unknown extended end.

    A competence month overlapping the training end still pays the apprentice;
    conversion applies from the first whole month after that end.

    Returns:
        The apprentice within training, otherwise a qualified permanent contract.

    Raises:
        MissingRequiredFactError: When the end or start needed to date it is unknown.
    """
    tracks = [
        t
        for t in ccnl.apprenticeship
        if isinstance(t, ApprenticeshipUnderClassification)
        and t.training_months is not None
        and level.code in t.destination_levels
        and (apprentice.track is None or apprentice.track == t.name)
    ]
    if len(tracks) != 1:
        return apprentice
    track = tracks[0]
    assert track.training_months is not None
    if (
        apprentice.months_elapsed < track.training_months
        and apprentice.training_ends_on is None
    ):
        return apprentice
    end = apprentice.training_ends_on
    if end is None:
        if (
            track.suspension_extension_over_days is not None
            and apprentice.suspension_days is None
        ):
            msg = "The extended apprenticeship training end is unknown"
            raise MissingRequiredFactError(
                msg,
                feature="base_salary",
                ruleset=ccnl.meta.ccnl_id,
                remediation=(
                    "State Apprentice.training_ends_on or Apprentice.suspension_days."
                ),
            )
        if hired_on is None:
            msg = "The apprenticeship start date is needed to date training completion"
            raise MissingRequiredFactError(
                msg,
                feature="base_salary",
                ruleset=ccnl.meta.ccnl_id,
                remediation=(
                    "State Employment.employment_period or Apprentice.training_ends_on."
                ),
            )
        end = _add_months(hired_on, track.training_months) - timedelta(days=1)
        end += timedelta(
            days=sum(
                days
                for days in apprentice.suspension_days or ()
                if track.suspension_extension_over_days is not None
                and days > track.suspension_extension_over_days
            )
        )
    return Permanent() if competence > end else apprentice
