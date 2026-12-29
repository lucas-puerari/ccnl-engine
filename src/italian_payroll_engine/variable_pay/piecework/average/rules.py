"""The hours of a pieceworker away, which hold the average profit.

Federmeccanica (text signed on 29 July 2026, p. 160; p. 156 for the injury) tops
the pay of the days up "fino al raggiungimento del normale trattamento economico
complessivo netto che avrebbe percepito se avesse lavorato"; Confapi (2017 text,
p. 138) says the same, and of the injury "che il lavoratore, se avesse lavorato", the
verb left out in print (p. 133).  The maternity has "l'intera retribuzione globale"
(p. 162; Confapi p. 140).  So each hour the worker would have worked holds the
profit he would have earned.  The clauses name no window: the engine reads the
hourly average of the quarter before, the one of the ferie (p. 124: "l'utile medio
di cottimo realizzato nei periodi di paga del trimestre immediatamente precedente").

A weekday holiday is one of those hours: L. 260/1949 art. 5 pays it "per i lavoratori
retribuiti a cottimo" with "il valore delle quote mobili sulla media oraria", and the
two CCNL bring the holiday of an absence to "l'intera retribuzione globale" (p. 124;
Confapi p. 104).  It counts for the hours of the day.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    PieceworkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.variable_pay.piecework.inputs import FEATURE

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["check_piecework_average", "days_away", "hours_within"]

_ZERO = Decimal(0)
_MONTHS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_FACT = "PeriodFacts.piecework_hourly_average"


def days_away(event: WorkEvent) -> dict[date, Decimal | None]:
    """Return the days of a suspension of art. 2120 c. 3 c.c. and their hours.

    Returns:
        The hours of a day taken by the hour, ``None`` for a whole day; empty for
        another event.  The day of an injury is worked and paid as such.
    """
    if isinstance(event, (SicknessEpisode, MaternityLeaveEvent)):
        return dict.fromkeys(_span(event.started_on, event.ended_on))
    if isinstance(event, WorkInjuryEvent):
        return dict.fromkeys(_span(event.injury_on + timedelta(days=1), event.ended_on))
    if isinstance(event, PaternityLeaveEvent):
        return dict.fromkeys(event.days)
    if isinstance(event, GenderViolenceLeaveEvent):
        return {
            **dict.fromkeys(event.days),
            **{item.day: item.hours for item in event.hours},
        }
    return {}


def _span(first: date, last: date) -> list[date]:
    return [first + timedelta(days=n) for n in range((last - first).days + 1)]


def hours_within(
    away: Mapping[date, Decimal], working: Decimal, month_hours: Decimal
) -> dict[date, Decimal]:
    """Return the hours of the days away within the hours of a month.

    Args:
        away: Hours the worker would have worked on each day away.
        working: Hours of all the working days of the month.
        month_hours: Hours the monthly pay is of (173 at full time).

    Returns:
        ``month_hours`` when every working day is away, whatever their number, else
        the hours of the days, never over ``month_hours``.  What is over or short is
        shared among the days in proportion.
    """
    total = sum(away.values(), _ZERO)
    if not total:
        return {}
    held = month_hours if total >= working else min(total, month_hours)
    return {day: hours * held / total for day, hours in away.items()}


def check_piecework_average(ccnl: CCNL, request: PeriodCalculationRequest) -> None:
    """Refuse an average the CCNL does not read or an event says otherwise.

    The hours of ``PieceworkEvent`` with the guarantee ``"average"`` are those of the
    ferie and of a trasferta, on the same average.  Dated on a day of a suspension
    they would count it a second time.  Only on a run of a month: the tredicesima, paid
    by such an event too, reads another window (Federmeccanica p. 135: the month
    before).

    Raises:
        InvalidInputError: Naming the field.
    """
    average = request.piecework_hourly_average
    if average is None:
        return
    rules = None if ccnl.work_rules is None else ccnl.work_rules.piecework
    apprentice = isinstance(request.contract_type, Apprentice)
    if average and (rules is None or (apprentice and not rules.apprentices)):
        msg = f"{ccnl.meta.ccnl_id} has no piecework for the worker"
        raise InvalidInputError(msg, field=_FACT, feature=FEATURE)
    if request.run is not None and request.run.run_kind not in _MONTHS:
        return
    away = {day for event in request.events for day in days_away(event)}
    for event in request.events:
        if isinstance(event, PieceworkEvent) and event.guarantee == "average":
            _check_hours(event, average, away)


def _check_hours(event: PieceworkEvent, average: Decimal, away: set[date]) -> None:
    """Refuse hours at another average, or on a day that already holds it.

    Raises:
        InvalidInputError: Naming the field.
    """
    if event.average_profit != average:
        msg = (
            f"the average of the quarter before is {average} in {_FACT} and "
            f"{event.average_profit} in PieceworkEvent.average_profit"
        )
        raise InvalidInputError(msg, field=_FACT, feature=FEATURE)
    if average and event.event_date in away:
        msg = (
            f"the hours at the average of {event.event_date.isoformat()} fall in an "
            f"absence that holds {_FACT}: they would count twice"
        )
        raise InvalidInputError(msg, field="PieceworkEvent.guarantee", feature=FEATURE)
