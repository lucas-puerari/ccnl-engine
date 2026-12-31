"""Default cases of the pay of the days of an absence.

Part of
``DEFAULT_CASES``: a day of
unpaid absence in January 2026 whose pay is stated, or left unknown.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.events import (
    AbsenceEvent,
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from italian_payroll_engine import PeriodInput
    from italian_payroll_engine.events import WorkEvent

__all__ = [
    "absence_cases",
    "child_sickness_cases",
    "coop_sickness_cases",
    "exam_day_cases",
    "monthly_supplementary_cases",
]


def coop_sickness_cases[C](
    pair: Callable[[PeriodInput, PeriodInput, str], C],
    request: Callable[[bool | None], PeriodInput],
) -> Mapping[str, tuple[C, ...]]:
    """Contrast stated and omitted facts for cooperative sickness.

    Returns:
        The regional fund and certified continuous-work cases.
    """
    base = request(False)
    (episode,) = base.facts.events
    assert isinstance(episode, SicknessEpisode)
    default = replace(
        base,
        employment=replace(
            base.employment,
            contract_type=FixedTerm(planned_months=12),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            roles=frozenset({"florovivaista"}),
        ),
        # Paid by the hour: without hours the default run would have no pay.
        facts=replace(
            base.facts, ordinary_hours_worked=ContributableHours(Decimal(120))
        ),
    )
    stated = replace(
        default,
        facts=replace(
            default.facts, events=(replace(episode, continuous_work_days_before=30),)
        ),
    )
    return {
        "EmployerProfile.extra_legem_fund_member": (
            pair(base, request(None), "extra_legem_fund_member"),
        ),
        "SicknessEpisode.continuous_work_days_before": (
            pair(stated, default, "continuous_work_days_before"),
        ),
    }


def _day_off(no_pay_due: bool | None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 1, 12), Decimal(8), Decimal("11.86"), no_pay_due=no_pay_due
    )


def _sick_child(born: date | None, paid_before: int | None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 1, 12),
        Decimal(36),
        end_date=date(2026, 1, 16),
        no_pay_due=False,
        suspends_accrual=False,
        reason="child_sickness",
        child_born_on=born,
        child_paid_days_before=paid_before,
    )


def child_sickness_cases[C](
    pair: Callable[[WorkEvent, WorkEvent, str], C],
) -> Mapping[str, tuple[C, ...]]:
    """Return the cases of the sickness of a public employee's child.

    Returns:
        The cases keyed ``Type.field``, built with ``pair``: within the thirty
        days of the year and past them.
    """
    born = date(2025, 6, 1)
    return {
        "AbsenceEvent.child_born_on": (
            pair(_sick_child(born, 0), _sick_child(None, 0), "child_born_on"),
        ),
        "AbsenceEvent.child_paid_days_before": tuple(
            pair(
                _sick_child(born, before),
                _sick_child(born, None),
                "child_paid_days_before",
            )
            for before in (0, 30)
        ),
    }


def exam_day_cases[C](
    pair: Callable[[WorkEvent, WorkEvent, str], C],
) -> Mapping[str, tuple[C, ...]]:
    """Contrast certified prior usage with an unstated exam day counter.

    Returns:
        The January exam day case for the paid study leave default.
    """
    stated = StudyPermitEvent(
        date(2026, 1, 12),
        StudyPermitKind.EXAM_SELECTION,
        Decimal("7.2"),
        days_taken_before=0,
    )
    return {
        "StudyPermitEvent.days_taken_before": (
            pair(stated, replace(stated, days_taken_before=None), "days_taken_before"),
        ),
    }


def monthly_supplementary_cases[C](
    pair: Callable[[WorkEvent, WorkEvent, str], C],
) -> Mapping[str, tuple[C, ...]]:
    """Contrast an agreed monthly threshold with the default missing fact.

    Returns:
        The part-time case with and without the agreed monthly hours.
    """
    stated = OvertimeEvent(
        date(2026, 1, 12),
        Decimal(3),
        kind=OvertimeKind.SUPPLEMENTARY,
        supplementary_hours_before=Decimal(19),
        agreed_monthly_hours=Decimal(80),
    )
    return {
        "OvertimeEvent.agreed_monthly_hours": (
            pair(
                stated,
                replace(stated, agreed_monthly_hours=None),
                "agreed_monthly_hours",
            ),
        ),
    }


def absence_cases[C](
    pair: Callable[[WorkEvent, WorkEvent, str], C],
) -> Mapping[str, tuple[C, ...]]:
    """Return the cases of the pay of an absence, built with ``pair``.

    Returns:
        The cases keyed ``Type.field``.
    """
    return {
        "AbsenceEvent.no_pay_due": (
            pair(_day_off(True), _day_off(None), "no_pay_due"),
            pair(_day_off(False), _day_off(None), "no_pay_due"),
        ),
    }
