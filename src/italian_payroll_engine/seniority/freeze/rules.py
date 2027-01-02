"""Months of a seniority freeze taken out of the months the increments count."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.freeze.models import SeniorityFreeze
from italian_payroll_engine.seniority.inputs import SeniorityFact

if TYPE_CHECKING:
    from italian_payroll_engine.seniority.models import SeniorityIncrements

__all__ = [
    "freezes_at",
    "freezes_of_hire",
    "frozen_training",
    "months_in_cohort",
    "months_without_freeze",
]


def frozen_training(
    rules: SeniorityIncrements, hired_on: date | None, training_end: date | None
) -> SeniorityIncrements:
    """Return ``rules`` with the training that matures no increment left out.

    Args:
        rules: Seniority rules of the CCNL.
        hired_on: First day of the apprenticeship, ``None`` when unknown.
        training_end: Its last day, ``None`` while it lasts.

    Returns:
        ``rules`` with a freeze from the hire to ``apprentice_counted_from``,
        or to the end of a training over before that day when the CCNL leaves
        it out too (``former_training_excluded``); ``rules`` itself without the
        clause, for a later hire or for a former training that counts.
    """
    start = rules.apprentice_counted_from
    if start is None or hired_on is None or hired_on >= start:
        return rules
    if training_end is not None and training_end < start:
        if not rules.former_training_excluded:
            return rules
        start = training_end + timedelta(days=1)
    freeze = SeniorityFreeze(valid_from=hired_on, valid_until=start)
    return rules.model_copy(update={"freezes": (*rules.freezes, freeze)})


def freezes_at(
    rules: SeniorityIncrements, level_code: str
) -> tuple[SeniorityFreeze, ...]:
    """Return the freezes of the increments of ``level_code``.

    Portieri art. 129: "Le anzianità utili ai fini della decorrenza della
    maturazione degli scatti per i vari profili professionali dei lavoratori non
    possono essere antecedenti alle seguenti".

    Returns:
        Those of the CCNL, with the time before the first day the CCNL counts
        for the level (``counted_from_by_level``).
    """
    start = rules.counted_from_by_level.get(level_code)
    if start is None:
        return rules.freezes
    return (*rules.freezes, SeniorityFreeze(valid_from=date.min, valid_until=start))


def freezes_of_hire(
    freezes: tuple[SeniorityFreeze, ...],
    months: int,
    competence: date,
    hired_on: date | None,
) -> tuple[SeniorityFreeze, ...]:
    """Return the ``freezes`` that apply to a worker by the day of the hire.

    UNEBA art. 48: the seniority is suspended from 1 June 2020 to 31 December
    2022 "con esclusione del personale neoassunto" of art. 80.  The hire date
    decides when stated; else the start of the service of ``months``.

    Returns:
        The freezes without the ones of staff hired by an earlier day.
    """
    return tuple(
        f
        for f in freezes
        if months_in_cohort(1, f.hired_until, competence, hired_on)
        or (hired_on is None and months_in_cohort(months, f.hired_until, competence))
    )


def _whole_months(start: date, end: date) -> int:
    months = (end.year - start.year) * 12 + end.month - start.month
    return months - (end.day < start.day)


def months_without_freeze(
    months: int,
    freezes: tuple[SeniorityFreeze, ...],
    counted_on: date,
    competence: date,
) -> int:
    """Return ``months`` less the frozen months aged since ``counted_on``.

    The months stated on ``counted_on`` are the caller's recognised
    service and are kept as they are; only the months the engine ages from
    that date to ``competence`` lose their overlap with a freeze.

    Returns:
        The months the increments count, never below zero.
    """
    frozen = 0
    for freeze in freezes:
        start = max(counted_on, freeze.valid_from)
        end = min(competence, freeze.valid_until)
        if start < end:
            frozen += _whole_months(start, end)
    return max(months - frozen, 0)


def matured_without_freeze(
    months: int,
    freezes: tuple[SeniorityFreeze, ...],
    fact: SeniorityFact,
    through: date,
    *,
    same_month: bool = False,
) -> int:
    """Remove service anniversaries that fall within a freeze.

    Returns:
        The months completed through the cutoff, less anniversaries in the
        frozen intervals after the fact's date. Freeze starts are inclusive.
    """
    frozen = 0
    for freeze in freezes:
        first, stop = freeze.valid_from, freeze.valid_until
        if same_month:
            first, stop = first.replace(day=1), stop.replace(day=1)
        if fact.as_of >= stop:
            continue
        if first <= fact.as_of:
            # A clock set during a freeze resumes on its first unfrozen day.
            resumed = SeniorityFact(fact.months, stop, fact.source)
            frozen += _aged_since(fact, through) - _aged_since(resumed, through)
            fact = resumed
            continue
        start = first - timedelta(days=1)
        end = min(through, stop - timedelta(days=1))
        if start < end:
            frozen += _aged_since(fact, end) - _aged_since(fact, start)
    return max(0, months - frozen)


def _aged_since(fact: SeniorityFact, through: date) -> int:
    """Return the anniversaries reached after the fact's reference date.

    Returns:
        Zero when the cutoff precedes that date, else newly completed months.
    """
    return max(0, (fact.service_months_on(through) or 0) - fact.months)


def months_in_cohort(
    months: int,
    hired_until: date | None,
    competence: date,
    hired_on: date | None = None,
) -> int:
    """Return ``months``, or 0 for a worker hired after ``hired_until``.

    CED art. 166: the increments, abrogated from 1 January 2019, keep
    maturing "esclusivamente per il personale in forza al 31-12-2018".
    The hire date decides when stated; else the service of ``months``
    ending on ``competence``, which at month precision counts a worker
    hired in the month after ``hired_until`` as in service.

    Returns:
        ``months`` for a worker in service on ``hired_until``, else 0.
    """
    if hired_until is None:
        return months
    if hired_on is not None:
        return months if hired_on <= hired_until else 0
    return months if months >= _whole_months(hired_until, competence) else 0
