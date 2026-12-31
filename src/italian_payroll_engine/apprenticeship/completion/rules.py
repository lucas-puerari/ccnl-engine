"""Dated completion of a CCNL apprenticeship training track.

At the end of the training the worker is paid at the level attained.  The
contribution benefits of the apprenticeship "sono mantenuti per un anno
dalla prosecuzione del rapporto di lavoro al termine del periodo di
apprendistato" (D.Lgs. 81/2015 art. 47 c. 7), for the employer and the
worker alike, at the rates in force just before the continuation (INPS
circ. 108/2018 par. 3.2-3.3, p. 12); not for an apprentice hired under art.
47 c. 4 from mobility or an unemployment benefit (par. 3.6.B, p. 18).
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.cohort.validators import require_cohort
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.errors import MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.inputs import FixedTerm
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "BENEFIT_HIRE_UNKNOWN",
    "BENEFIT_MONTHS",
    "benefit_hire_issue",
    "completed_contract",
    "contribution_contract",
    "contribution_contract_of",
    "training_end",
]

#: Months the contribution benefits last after the training (art. 47 c. 7).
BENEFIT_MONTHS = 12
#: Whether the benefits continue depends on the hire of the apprentice.
BENEFIT_HIRE_UNKNOWN = CalculationIssue(
    code="apprentice_benefit_hire_unknown",
    capability="inps_employer",
    message=(
        "the apprenticeship contribution rates continue for twelve months after "
        "the training (D.Lgs. 81/2015 art. 47 c. 7), not for an apprentice hired "
        "under art. 47 c. 4 from mobility or an unemployment benefit; the "
        "amounts shown keep the apprentice rates; state "
        "Apprentice.hired_on_unemployment_benefit"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="hired_on_unemployment_benefit",
)


def _add_months(start: date, months: int) -> date:
    year, month = divmod(start.year * 12 + start.month - 1 + months, 12)
    return date(year, month + 1, min(start.day, monthrange(year, month + 1)[1]))


def training_end(
    ccnl: CCNL,
    level: Level,
    apprentice: Apprentice,
    hired_on: date | None,
    competence: date | None = None,
) -> date | None:
    """Return the last day of training when the count or dates establish it.

    With the first day of competence and enough facts to date the end,
    recognize completion in that month even before the count reaches the term.

    Returns:
        The stated end, also on a track of no set length (Commercio art. 53:
        the caller knows the end of the plan) or when the qualified pay cap
        needs only a dated end and no track is named. Otherwise the end
        follows the hire, duration and qualifying suspensions; ``None``
        while the months are within the training and no end is stated, or
        when no single track covers the level.

    Raises:
        MissingRequiredFactError: When the end or start needed to date it is
            unknown, or the contract is older than the tracks and names none.
    """
    require_cohort(ccnl, level, apprentice, hired_on)
    if _can_use_declared_completion(ccnl, apprentice):
        return apprentice.training_ends_on
    tracks = [
        t
        for t in ccnl.apprenticeship
        if (
            t.training_months is not None
            or (
                isinstance(t, ApprenticeshipUnderClassification)
                and apprentice.training_ends_on is not None
            )
        )
        and level.code in t.destination_levels
        and (apprentice.track is None or apprentice.track == t.name)
    ]
    if len(tracks) != 1:
        return None
    if apprentice.training_ends_on is not None:
        return apprentice.training_ends_on
    track = tracks[0]
    assert track.training_months is not None
    below_term = apprentice.months_elapsed < track.training_months
    missing_suspensions = (
        track.suspension_extension_over_days is not None
        and apprentice.suspension_days is None
    )
    if below_term and (competence is None or hired_on is None or missing_suspensions):
        return None
    if missing_suspensions:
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
    end += timedelta(days=_extension(track, apprentice.suspension_days or ()))
    return None if below_term and end.replace(day=1) != competence else end


def _can_use_declared_completion(ccnl: CCNL, apprentice: Apprentice) -> bool:
    """Check whether the cap accepts a dated completion without a training track.

    Returns:
        Whether the qualified pay cap can use the employer's actual date.
    """
    return (
        ccnl.parameters.net_cap_after_training
        and apprentice.training_ends_on is not None
        and apprentice.track is None
    )


def _extension(
    track: ApprenticeshipPercentage | ApprenticeshipUnderClassification,
    suspensions: tuple[int, ...],
) -> int:
    """Return the days the suspensions add to the training.

    Returns:
        The whole length of each one over the days of the track, when they reach
        together its total; zero without the rule.
    """
    over = track.suspension_extension_over_days
    if over is None:
        return 0
    counted = sum(days for days in suspensions if days > over)
    return counted if counted >= (track.suspension_extension_total_days or 0) else 0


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
    """
    end = training_end(ccnl, level, apprentice, hired_on)
    return Permanent() if end is not None and competence > end else apprentice


def contribution_contract(
    apprentice: Apprentice, end: date | None, competence: date
) -> Apprentice | None:
    """Return the apprentice whose rates a qualified run still pays.

    Args:
        apprentice: The apprenticeship with its elapsed count in competence.
        end: Last day of the training (:func:`training_end`).
        competence: First day of the competence month of the run.

    Returns:
        The apprentice with its count in the last training month, for a
        month starting within :data:`BENEFIT_MONTHS` after the end, unless
        hired under art. 47 c. 4; ``None`` otherwise.

    At 24 elapsed months in November after an October end, retain month 23.
    On EUR 1,570, the employer IVS is 1,570 x 3% = 47.10 rather than
    1,570 x 10% = 157.00, a reduction of 109.90 before other charges.
    """
    if end is None or competence <= end:
        return None
    if apprentice.hired_on_unemployment_benefit is True:
        return None
    if competence > _add_months(end, BENEFIT_MONTHS):
        return None
    retained_months = (competence.year - end.year) * 12 + competence.month - end.month
    return replace(
        apprentice, months_elapsed=max(0, apprentice.months_elapsed - retained_months)
    )


def contribution_contract_of(ctx: RunContext) -> Permanent | FixedTerm | Apprentice:
    """Return the contract the contributions of the run are charged on.

    Returns:
        The apprentice of the twelve months after the training, recorded
        when the context was built, else the contract of the request.
    """
    return ctx.contribution_apprentice or ctx.request.contract_type


def benefit_hire_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing hire of a run within the twelve months, if unknown.

    Returns:
        :data:`BENEFIT_HIRE_UNKNOWN` when the run keeps the apprentice rates
        and the apprentice does not state whether art. 47 c. 4 applies.
    """
    benefit = ctx.contribution_apprentice
    if benefit is not None and benefit.hired_on_unemployment_benefit is None:
        return BENEFIT_HIRE_UNKNOWN
    return None
