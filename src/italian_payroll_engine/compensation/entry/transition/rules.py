"""Resolve a time-limited entry classification to its target level."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.compensation.entry.service.rules import (
    Absences,
    past_service,
)
from italian_payroll_engine.compensation.entry.step.rules import (
    chain_entry,
    months_later,
    months_on_level,
    steps_on_months,
)
from italian_payroll_engine.compensation.models import Level
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
)

#: No time out of effective service.
_NO_ABSENCE = Absences()


def require_effective_salary(
    ccnl: CCNL,
    level: Level,
    contract_type: object,
    as_of: date,
    started_on: date | None,
    hired_on: date | None = None,
    seniority: SeniorityFact | None = None,
    absent: Absences = _NO_ABSENCE,
) -> Level:
    """Preflight the mandatory transition and return the level actually paid.

    ``absent`` is the time not of effective service the run knows, for a
    level counted in months of effective service.

    Returns:
        Effective level with a salary on ``as_of``.
    """
    require_preserved_seniority(
        ccnl,
        level,
        contract_type,
        as_of,
        started_on,
        hired_on,
        seniority.months_in_month(as_of.year, as_of.month) if seniority else None,
        earned=seniority.earned if seniority else None,
        absent=absent,
    )
    effective = transitioned_level(
        ccnl, level, contract_type, as_of, started_on, hired_on=hired_on, absent=absent
    )
    with rule_scope(ruleset=ccnl.meta.ccnl_id, feature="base_salary"):
        effective.base_salary.value_at(as_of)
    return effective


def require_preserved_seniority(
    ccnl: CCNL,
    level: Level,
    contract_type: object,
    as_of: date,
    started_on: date | None,
    hired_on: date | None,
    months: int | None,
    *,
    earned: EarnedIncrements | None = None,
    absent: Absences | None = None,
) -> None:
    """Refuse promotions that would reprice previously matured junior steps.

    Raises:
        InvalidInputError: If prior-level step amounts cannot be preserved.
    """
    if ccnl.parameters.seniority_increments.maximum_count == 0 or _repriced_at_once(
        ccnl
    ):
        return
    if (
        level.transition_to is not None
        and months is not None
        and months >= 24
        and earned is None
        and transitioned_level(
            ccnl,
            level,
            contract_type,
            as_of,
            started_on,
            hired_on=hired_on,
            absent=absent,
        ).code
        != level.code
    ):
        msg = (
            "junior promotion with matured seniority steps needs preserved "
            "prior-level increments and unfinished biennium"
        )
        raise InvalidInputError(msg, field="Employment.seniority", feature="seniority")


def _repriced_at_once(ccnl: CCNL) -> bool:
    """Return whether the CCNL says a promotion reprices the matured steps.

    Metalmeccanica artigianato art. 57: "il valore degli scatti già maturati
    sarà rivalutato sul minimo tabellare della nuova categoria".

    Returns:
        False for a CCNL without the clause: its reading is not known.
    """
    rule = ccnl.parameters.seniority_increments.on_promotion
    return rule is not None and not rule.at_next_increment and not rule.kept_fixed


def transitioned_level(
    ccnl: CCNL,
    level: Level,
    contract_type: object,
    as_of: date,
    started_on: date | None,
    *,
    hired_on: date | None = None,
    absent: Absences | None = None,
) -> Level:
    """Return the target level when tenure or a mandatory cutoff has passed.

    A level counted in months of effective service
    (``Level.transition_service_months``) runs them from ``hired_on``,
    pushed later by the ``absent`` days; ``None`` keeps the level, which only
    the run that knows the days resolves (:func:`require_effective_salary`).

    Returns:
        The effective level for this month's pay.

    """
    target = level.transition_to
    if target is None:
        return level
    if level.transition_by is not None and as_of >= level.transition_by:
        return ccnl.level_by_code(target)
    if isinstance(contract_type, Apprentice):
        # A destination-level apprenticeship track supplies its own pay ladder;
        # the ordinary entry-level promotion must not override that ladder.
        return (
            level
            if any(
                track.type == "under_classification"
                for track in ccnl.apprenticeship_tracks_for(level.code)
            )
            else _apprentice_level(ccnl, level, target, contract_type)
        )
    if (months := level.transition_service_months) is not None:
        return _service_level(ccnl, (level, target, months), as_of, hired_on, absent)
    wait = level.transition_after_months
    if level.transition_hire_bands and (hired_on or started_on) is not None:
        wait = _cohort_wait(level, hired_on)
    if started_on is None and hired_on is not None and chain_entry(ccnl, level):
        started_on = hired_on
    if wait is None or started_on is None:
        return level  # The missing-fact issue blocks the provisional minimum.
    return _waited_level(
        ccnl,
        (level, target, wait),
        contract_type,
        as_of,
        started_on,
        hired_on=hired_on,
        absent=absent,
    )


def _cohort_wait(level: Level, hired_on: date | None) -> int:
    """Return the months on the level of the workers hired with this one.

    Returns:
        The wait of the latest hire band that starts by ``hired_on``.

    Raises:
        InvalidInputError: If the hire date is unknown or before every band.
    """
    if hired_on is None:
        msg = "hire date is required to select the junior transition cohort"
        raise InvalidInputError(
            msg, field="Employment.employment_period", feature="base_salary"
        )
    matching = [b for b in level.transition_hire_bands if hired_on >= b.hired_from]
    if not matching:
        msg = (
            f"the clause that moves workers up from level {level.code} does not "
            "cover a hire before its first cohort: state the level they hold"
        )
        raise InvalidInputError(
            msg, field="Employment.level_started_on", feature="base_salary"
        )
    return max(matching, key=lambda band: band.hired_from).after_months


def _waited_level(
    ccnl: CCNL,
    entry: tuple[Level, str, int],
    contract_type: object,
    as_of: date,
    started_on: date,
    *,
    hired_on: date | None,
    absent: Absences | None,
) -> Level:
    """Return the target level once ``wait`` months on the level are past.

    A chain of steps (Logistica art. 6, riders: parametro 110, "trascorsi 6
    mesi" 116, "trascorsi ulteriori 9 mesi" 119) runs each next step from
    the day the previous one was reached.

    Returns:
        The level of the month: the entry one, the target or a later step.
    """
    level, target, wait = entry
    if months_on_level(level, started_on, as_of) < wait:
        return level
    reached = ccnl.level_by_code(target)
    if not steps_on_months(reached):
        return reached
    return transitioned_level(
        ccnl,
        reached,
        contract_type,
        as_of,
        months_later(started_on, wait),
        hired_on=hired_on,
        absent=absent,
    )


def _service_level(
    ccnl: CCNL,
    entry: tuple[Level, str, int],
    as_of: date,
    hired_on: date | None,
    absent: Absences | None,
) -> Level:
    """Return the target level once the months of effective service are past.

    Args:
        ccnl: The CCNL.
        entry: The entry level, its target and its months of service.
        as_of: First day of the competence month.
        hired_on: First day of the employment.
        absent: Time not of effective service, ``None`` when not given.

    Returns:
        The effective level for this month's pay; the entry level when the
        days are not given, or the hire date of a level that pays without it
        (``Level.transition_hire_optional``).

    Raises:
        InvalidInputError: If the hire date of another level is unknown.
    """
    level, target, months = entry
    if absent is None or (hired_on is None and level.transition_hire_optional):
        return level
    if hired_on is None:
        msg = "hire date is required to count the months of effective service"
        raise InvalidInputError(
            msg, field="Employment.employment_period", feature="base_salary"
        )
    served = past_service(hired_on, months, absent, as_of)
    return ccnl.level_by_code(target) if served else level


def _apprentice_level(
    ccnl: CCNL, level: Level, target: str, apprentice: Apprentice
) -> Level:
    """Return the target level once the months of apprenticeship are past.

    Logistica art. 6: the 6J apprentices "saranno inquadrati al 6° livello
    dopo 24 mesi", counted on ``Apprentice.months_elapsed``.

    Returns:
        The effective level for this month's pay.

    Raises:
        InvalidInputError: If the CCNL sets no promotion for apprentices.
    """
    wait = level.transition_apprentice_months
    if wait is None:
        msg = "entry-level apprenticeship requires its own progression"
        raise InvalidInputError(
            msg, field="Employment.level_code", feature="base_salary"
        )
    promoted = apprentice.months_elapsed >= wait
    return ccnl.level_by_code(target) if promoted else level
