"""The days a CCNL keeps the job of an occupational disease, and pays it.

Edilizia Artigianato art. 28: "In caso di malattia professionale, l'operaio
non in prova ha diritto alla conservazione del posto per un periodo di nove
mesi consecutivi", also in all "nell'arco di dodici mesi consecutivi", while
an injury keeps it to the recovery.  The firm pays the treatment and accrues
the percentages "entro i limiti della conservazione del posto".
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules

__all__ = ["DISEASE_UNSTATED", "disease_notice", "paid_span"]

#: An injury past the days a CCNL keeps the job of an occupational disease.
DISEASE_UNSTATED = "occupational_disease_unstated"
_FACT = "disease_days_before"


def _last_day(rules: InjuryRules | None, start: date, before: int) -> date | None:
    """Return the last day the job of a disease that began on ``start`` is kept.

    Returns:
        ``None`` when the CCNL sets no limit apart; the day before ``start``,
        or an earlier one, when ``before`` days already used the whole limit.
    """
    clause = None if rules is None else rules.hourly_integration
    if clause is None or clause.disease_days is None:
        return None
    return start + timedelta(days=clause.disease_days - before - 1)


def paid_span(
    rules: InjuryRules | None, event: WorkInjuryEvent, span: tuple[date, date]
) -> tuple[date, date]:
    """Return the days of ``span`` within the job retention of a disease.

    Returns:
        ``span`` for an injury or a CCNL without a limit; else its days up to
        the last one the job is kept, which may precede the first: none.
    """
    before = event.disease_days_before
    if before is None:
        return span
    last = _last_day(rules, event.injury_on, before)
    return span if last is None else (span[0], min(span[1], last))


def disease_notice(
    rules: InjuryRules | None, event: WorkInjuryEvent, last_day: date
) -> tuple[CalculationIssue, ...]:
    """Return the notice of an absence the limit of a disease would have ended.

    Returns:
        One notice, which does not block the run, when the caller does not say
        whether the absence is an occupational disease and ``last_day`` is past
        the days the CCNL keeps the job of one; else nothing.
    """
    kept = _last_day(rules, event.injury_on, 0)
    stated = event.disease_days_before is not None
    if stated or kept is None or last_day <= kept:
        return ()
    return (
        CalculationIssue(
            code=DISEASE_UNSTATED,
            capability="workplace_injury",
            message=(
                "the CCNL keeps the job of an occupational disease, and pays it, "
                f"to {kept.isoformat()} here: the absence is paid as an injury, "
                "without that limit; for a disease state "
                f"WorkInjuryEvent.{_FACT}, 0 for the first one"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact=_FACT,
            blocks=False,
        ),
    )
