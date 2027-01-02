"""The service as an operaio before the passage to impiegato, for the ferie.

Chimica PMI art. 9 A (text of 2009, PDF p. 44): "L'anzianità di servizio afferente
al periodo antecedente alla data di assegnazione alla qualifica impiegatizia è
considerata utile per il 50% della sua entità agli effetti delle ferie, e per il
100% del trattamento di malattia ed infortunio e del preavviso".  The increments
too count it whole, so the seniority of the worker stays one and the ferie alone
read less of it.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.leave.accrual.models import AccrualFacts
    from italian_payroll_engine.leave.models import LeaveRules

__all__ = [
    "OPERAIO_SERVICE",
    "ferie_months",
    "operaio_service_notice",
    "rotation_notice",
]

#: The ferie count in part a service as an operaio the seniority does not state.
OPERAIO_SERVICE = "leave_operaio_service_not_stated"


def rotation_notice(
    rules: LeaveRules, facts: AccrualFacts
) -> tuple[CalculationIssue, ...]:
    """Return a nonblocking notice when shift permits use an assumed rotation.

    Returns:
        The notice when an active supplement provisionally credits the hours.
    """
    if facts.qualifying_shifts is not None:
        return ()
    for permit in rules.permits:
        for item in permit.extra_hours:
            if item.assume_qualifying_at_weekly_shifts is None or not item.applies(
                facts.last_day,
                facts.subsector,
                None,
                facts.weekly_shifts,
                roles=facts.roles,
                hired_on=facts.hired_on,
            ):
                continue
            return (
                CalculationIssue(
                    code="leave_qualifying_rotation_assumed",
                    message=(
                        "shift permits provisionally count the stated rotation as "
                        "qualifying; state Employment.qualifying_shifts to confirm "
                        "whether its shifts include the required night or weekend work"
                    ),
                    status=CalculationStatus.PROVISIONAL,
                    source=item.provenance.location,
                    capability="leave",
                    cause=IssueCause.CONDITION,
                    blocks=False,
                ),
            )
    return ()


def _counted(rules: LeaveRules, months: int | None, earlier: int) -> int | None:
    accrual = rules.ferie_accrual
    share = None if accrual is None else accrual.operaio_service_share
    if months is None or share is None:
        return months
    return math.floor(months - earlier * (1 - share))


def ferie_months(rules: LeaveRules, facts: AccrualFacts) -> int | None:
    """Return the months of service the ferie of the worker count.

    Returns:
        The seniority, less the part of the months as an operaio a CCNL with
        the clause does not count; ``None`` when the seniority is not known.
    """
    return _counted(rules, facts.seniority_months, facts.operaio_months or 0)


def operaio_service_notice(
    rules: LeaveRules, facts: AccrualFacts
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a service as an operaio that could change the ferie.

    Returns:
        A notice when the seniority does not say how much of it was served as
        an operaio and all of it would give fewer days; nothing otherwise.
    """
    months, day = facts.seniority_months, facts.last_day
    if months is None or facts.operaio_months is not None:
        return ()
    whole = rules.annual_days(months, day, facts.roles)
    least = rules.annual_days(_counted(rules, months, months), day, facts.roles)
    if whole == least:
        return ()
    return (
        CalculationIssue(
            code=OPERAIO_SERVICE,
            message=(
                f"the ferie accrue at {whole} days a year on the whole seniority; "
                "the CCNL counts in part the service as an operaio before the "
                f"passage to impiegato, down to {least} days: state "
                "SeniorityFact.operaio_months, 0 for none"
            ),
            status=CalculationStatus.FINAL,
            capability="leave",
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
