"""The least a worker is paid for the hours worked by piecework."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import rule_scope
from ccnl_engine.errors import InvalidInputError, MissingRuleError
from ccnl_engine.limitation.models import LimitationStatus
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.variable_pay.piecework.inputs import FEATURE

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.variable_pay.piecework.inputs import PieceworkEvent
    from ccnl_engine.variable_pay.piecework.models import PieceworkRules
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "PieceworkFloor",
    "piecework_floor",
    "piecework_in_premiums",
    "piecework_rules",
]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class PieceworkFloor:
    """The least profit of the hours of an event.

    Attributes:
        share: Share of the hourly minimo; ``None`` when the CCNL sets none
            for the level or the kind of hours.
        hourly_minimum: Hourly minimo the share is of.
        guaranteed: Share of the average profit; ``None`` without one.
        amount: The least profit of the hours, rounded to the cent.
    """

    share: Decimal | None
    hourly_minimum: Decimal
    guaranteed: Decimal | None
    amount: Decimal


def _missing_text(ccnl: CCNL | None) -> str:
    """Return the text a declared limitation of the piecework looks for.

    Returns:
        What closes the limitation, empty when the CCNL declares none.
    """
    found = [
        limitation.remediation
        for limitation in (() if ccnl is None else ccnl.limitations)
        if limitation.capability == FEATURE
        and limitation.status is LimitationStatus.UNSOURCED
    ]
    return "".join(f": its text is not held. {text}" for text in found)


def piecework_rules(event: PieceworkEvent, terms: HourlyTerms) -> PieceworkRules:
    """Return the piecework rules of the CCNL of the run.

    Returns:
        ``work_rules.piecework``.

    Raises:
        MissingRuleError: When the CCNL states none.
        InvalidInputError: When the worker is an apprentice the CCNL does not
            let be paid by piecework, or the profit is stated as an element.
    """
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    rules = None if work is None else work.piecework
    if rules is None:
        msg = (
            f"the CCNL ({terms.ruleset}) has no piecework minimum in its data"
            f"{_missing_text(terms.ccnl)}"
        )
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=FEATURE,
            remediation=(
                "Check the minimum by hand and state the whole profit as a "
                "BonusEvent of kind 'commission'."
            ),
        )
    if rules.element is not None:
        msg = (
            "the CCNL counts the piecework profit in the percentages of the hours: "
            f"state it as an IndividualElement of code {rules.element!r}"
        )
        raise InvalidInputError(msg, field="PieceworkEvent", feature=FEATURE)
    if terms.apprentice and not rules.apprentices:
        msg = "the CCNL does not let an apprentice be paid by piecework"
        raise InvalidInputError(msg, field="PieceworkEvent", feature=FEATURE)
    return rules


def piecework_floor(
    event: PieceworkEvent, rules: PieceworkRules, terms: HourlyTerms
) -> PieceworkFloor:
    """Return the least profit of the hours of ``event``.

    Returns:
        The hours times the minimum share of the hourly minimo of the level,
        or times the guaranteed share of the average profit when higher.

    Raises:
        MissingRuleError: When the CCNL has no share for the kind of hours,
            or the run no pay chain.
    """
    day = event.event_date
    if terms.ccnl is None or terms.chain is None:
        msg = "the run has no monthly minimo a piecework profit is measured on"
        raise MissingRuleError(msg, as_of=day, feature=FEATURE)
    guarantee = None
    if event.guarantee is not None:
        guarantee = rules.guarantees.get(event.guarantee)
        if guarantee is None:
            msg = f"the CCNL guarantees no share for the hours {event.guarantee!r}"
            raise MissingRuleError(msg, as_of=day, feature=FEATURE)
    series = rules.minimum_of(terms.level_code, terms.roles)
    if guarantee is not None and not guarantee.with_minimum:
        series = None
    with rule_scope(ruleset=terms.ruleset, feature=FEATURE):
        share = None if series is None else series.value_at(day)
        divisor = terms.ccnl.parameters.hourly_divisor.value_at(day)
    minimo = terms.chain.base / divisor
    least = event.hours * minimo * (share or _ZERO)
    guaranteed = None
    if guarantee is not None:
        guaranteed = guarantee.share * (event.average_profit or _ZERO)
        least = max(least, event.hours * guaranteed)
    return PieceworkFloor(share, minimo, guaranteed, money(least))


def piecework_in_premiums(terms: HourlyTerms, day: date) -> Decimal:
    """Return what the minimum profit adds to the monthly base of a premium.

    Returns:
        The minimum share of the monthly minimo for a worker with the role
        the CCNL names; zero for any other, or for a level without a share.
    """
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    rules = None if work is None else work.piecework
    if (
        rules is None
        or terms.chain is None
        or rules.premium_role is None
        or rules.premium_role not in (terms.roles or ())
    ):
        return _ZERO
    series = rules.minimum_of(terms.level_code, terms.roles)
    if series is None:
        return _ZERO
    with rule_scope(ruleset=terms.ruleset, feature=FEATURE):
        return terms.chain.base * series.value_at(day)
