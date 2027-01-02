"""The rate of the waiting days by the absences of the year before.

Legno arredamento art. 76 B (PDF p. 43 of the renewal of 2026): the first three
days are paid 50%, and 100% when the illness lasts more than nine days or "nel
precedente anno solare" the worker was absent "per un numero massimo di 3 volte
per eventi dovuti a malattia e/o infortunio non sul lavoro".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.sickness.history.models import INJURY_RECORD_PREFIX

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.integration.condition.models import (
        ShortAbsenceReduction,
    )

__all__ = ["previous_year_issues", "previous_year_rate"]

_ONE = Decimal(1)


def _counted_year(treatment: YearTreatment) -> int:
    """Return the calendar year before the first day of the illness.

    Returns:
        That of the illness a relapse continues.
    """
    return treatment.chain[-1].started_on.year - 1


def _absences(treatment: YearTreatment) -> int:
    """Return the recorded absences that started in the year before.

    Returns:
        The illnesses of any length; a relapse goes on with its illness, and a
        work injury recorded for the comporto is no absence of the clause.
    """
    year = _counted_year(treatment)
    return sum(
        e.started_on.year == year
        and e.relapse_of is None
        and not e.episode_id.startswith(INJURY_RECORD_PREFIX)
        for e in treatment.earlier
    )


def _reduction(treatment: YearTreatment) -> ShortAbsenceReduction | None:
    """Return the clause when the illness is as short as it asks.

    Returns:
        ``None`` without a clause or for an illness, with the days it
        continues, longer than its ``max_days``.
    """
    short = treatment.rules.short_absences
    days = treatment.offset + treatment.episode.days
    return None if short is None or days > short.max_days else short


def previous_year_rate(treatment: YearTreatment, waiting_day: int) -> Decimal:
    """Return the rate of a waiting day by the absences of the year before.

    Returns:
        ``1`` without a clause, past its first days, for a longer illness or
        with too few absences recorded.
    """
    short = _reduction(treatment)
    if short is None or waiting_day > short.first_days:
        return _ONE
    return short.rate_of(1 + _absences(treatment))


def _year_recorded(treatment: YearTreatment) -> bool:
    """Return whether the absences of the year before are all recorded.

    Returns:
        ``True`` without employment in that year; else whether the record
        starts with it or with the hire, or has no stated start and the run
        opened with the payroll of before.
    """
    worker, year = treatment.worker, _counted_year(treatment)
    hired = worker.hired_on or date.min
    if hired > date(year, 12, 31):
        return True
    if worker.known_from is None:
        return worker.history_carried
    return worker.known_from <= max(hired, date(year, 1, 1))


def previous_year_issues(treatment: YearTreatment) -> list[CalculationIssue]:
    """Return the notice of absences of the year before that are not known.

    Returns:
        A notice that leaves the payslip payable when the waiting days are paid
        in full and days of the year before, in this employment, are not
        recorded; else nothing.
    """
    if treatment.rules.short_absences is None:
        return []
    if (
        _year_recorded(treatment)
        or _reduction(treatment) is None
        or previous_year_rate(treatment, 1) != _ONE
    ):
        return []
    return [
        CalculationIssue(
            code="sickness_previous_year_unknown",
            message=(
                f"sickness episode '{treatment.episode.episode_id}': the waiting "
                "days are paid less after too many absences in the year before, "
                "which is not recorded in full: they are paid in full; state the "
                "episodes of that year and OpeningBalances.sickness_known_from"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="sickness_known_from",
            capability="sickness",
            blocks=False,
        )
    ]
