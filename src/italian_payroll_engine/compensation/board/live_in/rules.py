"""The monthly value of the board a live-in worker takes from the employer.

Commercio art. 233 (2026 text, PDF p. 237): the provincial rules on
"coabitazione, vitto e alloggio" in force on 30 June 1973 stay in force;
"In caso di carenza di norme locali", board and lodging are worth half of
the retribuzione di fatto of art. 212, board of two meals a third, of one
meal a quarter, lodging a fifth.  The retribuzione di fatto is the pay of
the run's chain at the worker's hours: base, seniority, the CCNL allowances
paid in cash and the worker's individual elements; overtime and other event
pay are not in it (art. 212).  A stated local value stands in for the share.

What the value does is set by the worker's charge: a worker who pays the
board has it withheld from the net pay; otherwise it is a benefit in kind
of the TFR base (art. 2120 c.c.; Commercio art. 253, PDF p. 247, leaves out
of it "le prestazioni in natura, quando sia previsto un corrispettivo a
carico del lavoratore") and of the notice indemnity (art. 2121 c. 3 c.c.: "Fa
parte della retribuzione anche l'equivalente del vitto e dell'alloggio dovuto
al prestatore di lavoro").  The value changes no tax or INPS base: the meals
the employer provides are not income (art. 51 c. 2 lett. c TUIR), and the
taxable value of a lodging is the fringe benefit of art. 51 c. 4 lett. c
TUIR, built on the rendita catastale, which the caller states as a
:class:`~italian_payroll_engine.variable_pay.inputs.FringeEvent`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.board.price.inputs import (
    FEATURE,
    BoardTakenEvent,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "CHARGE_UNSTATED",
    "LOCAL_RULE_UNSTATED",
    "LODGING_FRINGE",
    "LiveInValue",
    "free_board_value",
    "live_in_value",
]

#: Blocker of a live-in board whose charge to the worker is not stated.
CHARGE_UNSTATED = "live_in_board_charge_unstated"
#: Notice of a value taken from the CCNL share, no local rule stated.
LOCAL_RULE_UNSTATED = "live_in_board_local_rule_unstated"
#: Notice of a lodging whose fringe benefit the caller states.
LODGING_FRINGE = "live_in_lodging_fringe_benefit"
#: The kinds of live-in board that include a lodging.
_LODGING_KINDS = frozenset({"board_and_lodging", "lodging"})
_FIELD = "BoardTakenEvent.live_in_value"


@dataclass(frozen=True, slots=True)
class LiveInValue:
    """The value of a live-in board of the month and what the run reports.

    Attributes:
        amount: Monthly value, rounded to the cent.
        inputs: What the value is computed from, for the decision.
        issues: The blocker of an unstated charge and the notices of the
            CCNL share and of the lodging's fringe benefit.
    """

    amount: Decimal
    inputs: dict[str, Decimal | str] = field(default_factory=dict)
    issues: tuple[CalculationIssue, ...] = ()


def _divisor(hourly: HourlyTerms, kind: str, event: BoardTakenEvent) -> Decimal:
    """Return the divisor of the pay the CCNL values ``kind`` at.

    Returns:
        The divisor in force on the event date.

    Raises:
        InvalidInputError: When the CCNL values no live-in board on that
            day: the caller states the value.
    """
    ccnl = hourly.ccnl
    rules = None if ccnl is None else ccnl.work_rules
    shares = None if rules is None else rules.live_in_board
    series: TimeSeries | None = None if shares is None else getattr(shares, kind)
    period = None if series is None else series.period_at(event.event_date)
    divisor = None if period is None else period.value
    if divisor is None:
        msg = (
            f"BoardTakenEvent: the CCNL values no live-in {kind} on "
            f"{event.event_date.isoformat()}: state BoardTakenEvent.live_in_value"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
    return divisor


def _pay(hourly: HourlyTerms) -> Decimal:
    """Return the retribuzione di fatto of the run's chain.

    Returns:
        Base, seniority and cash allowances of the chain, rounded.

    Raises:
        InvalidInputError: When the run has no pay chain to measure it on.
    """
    chain = hourly.pay_chain
    if chain is None:
        msg = "BoardTakenEvent: the run has no pay to value the live-in board on"
        raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
    return money(chain.base + chain.seniority + chain.allowances_total)


def _notice(code: str, message: str) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability=FEATURE,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _issues(event: BoardTakenEvent, kind: str) -> tuple[CalculationIssue, ...]:
    """Return the blocker of an unstated charge and the notices of the board.

    Returns:
        The notice of the CCNL share without a local value, the blocker of
        an unstated charge, the notice of a lodging's fringe benefit.
    """
    issues: list[CalculationIssue] = []
    if event.live_in_value is None:
        issues.append(
            _notice(
                LOCAL_RULE_UNSTATED,
                f"the live-in {kind} is valued at the share of the pay the CCNL "
                "sets without local rules (Commercio art. 233); a provincial "
                "rule in force stands in for it: state "
                "BoardTakenEvent.live_in_value",
            )
        )
    if event.live_in_charged is None:
        issues.append(
            CalculationIssue(
                code=CHARGE_UNSTATED,
                capability=FEATURE,
                message=(
                    f"whether the worker pays the live-in {kind} is not stated "
                    "(BoardTakenEvent.live_in_charged): neither withheld from "
                    "the net pay nor added to the TFR base"
                ),
                status=CalculationStatus.INCOMPLETE,
                fact="live_in_charged",
            )
        )
    elif kind in _LODGING_KINDS:
        paid = "less what the worker pays for it, " if event.live_in_charged else ""
        issues.append(
            _notice(
                LODGING_FRINGE,
                "the lodging is a fringe benefit of art. 51 c. 4 lett. c TUIR "
                f"(rendita catastale and the employer's expenses, {paid}not its "
                "CCNL value): state it as a FringeEvent, or the tax and INPS "
                "bases leave it out",
            )
        )
    return tuple(issues)


def live_in_value(event: BoardTakenEvent, hourly: HourlyTerms) -> LiveInValue:
    """Value the live-in board of the event for the month.

    Returns:
        The stated local value or the CCNL share of the run's pay, with
        what it is computed from and the issues of the board; without a
        stated value, a CCNL that values no such board or a run without pay
        is rejected (:func:`_divisor`, :func:`_pay`).
    """
    kind = str(event.live_in)
    issues = _issues(event, kind)
    if event.live_in_value is not None:
        inputs: dict[str, Decimal | str] = {
            "live_in": kind,
            "stated_value": event.live_in_value,
        }
        return LiveInValue(money(event.live_in_value), inputs, issues)
    divisor = _divisor(hourly, kind, event)
    pay = _pay(hourly)
    inputs = {"live_in": kind, "retribuzione_di_fatto": pay, "divisor": divisor}
    return LiveInValue(money(pay / divisor), inputs, issues)


def free_board_value(events: Iterable[object], hourly: HourlyTerms) -> Decimal:
    """Return the monthly value of the live-in board the worker does not pay.

    Returns:
        The sum over the ``events``; zero without one, and for a board the
        worker pays or whose charge is not stated.
    """
    free = (
        live_in_value(event, hourly).amount
        for event in events
        if isinstance(event, BoardTakenEvent)
        and event.live_in is not None
        and event.live_in_charged is False
    )
    return sum(free, Decimal(0))
