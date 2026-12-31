"""Keep the pay of a trasferta at the one of the province it is worked in.

Edilizia ANCE, art. 21 A (PDF p. 25): the minimo, the contingenza, the indennità
territoriale and the diaria of the province of origin "non può essere inferiore"
to the minimo, the contingenza and the indennità territoriale "della
circoscrizione in cui si svolgono i lavori. L'eventuale integrazione è
corrisposta a titolo di indennità territoriale temporanea".  The minimo and the
contingenza are national: the two indennità territoriali and the diaria decide.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.territorial.loaders import load_territorial_tables
from italian_payroll_engine.territorial.rules import table_for
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["host_supplement"]

_ZERO = Decimal(0)
_FEATURE = "travel_allowance"
_REMEDY = "Pay the indennità territoriale temporanea as an event of its own."


def host_supplement(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> Decimal:
    """Return the integration up to the pay of the host province.

    Args:
        event: The days away, with the province they are worked in.
        terms: The travel rules of the CCNL.
        daily: The diaria of each day.

    Returns:
        For every day, the hours worked times what the element of the host
        province has over the one of the province of origin, less the diaria;
        zero when the event states no other province, the diaria reaches it or
        the worker's role absorbs the diaria.

    Raises:
        MissingRuleError: When the CCNL has no such clause, the hours of the day
            are not stated or a province has no amount for the level.
    """
    if event.host_province is None:
        return _ZERO
    rules = None if terms is None else terms.resolved(event.event_date)
    if terms is None or rules is None or rules.host_element is None:
        msg = "the CCNL has no sourced rule on the pay of the host province"
        raise MissingRuleError(
            msg, as_of=event.event_date, feature=_FEATURE, remediation=_REMEDY
        )
    if not terms.entitled(rules, event.event_date):
        return _ZERO
    if event.worked_hours is None:
        msg = "state worked_hours, the hours of each day away"
        raise MissingRuleError(
            msg, as_of=event.event_date, feature=_FEATURE, remediation=_REMEDY
        )
    origin = None if terms.hourly is None else terms.hourly.work_province
    host, own = (
        _hourly_element(event, terms.hourly, rules.host_element, province)
        for province in (event.host_province, origin)
    )
    due = (host - own) * event.worked_hours - daily
    return money(max(due, _ZERO) * event.days)


def _hourly_element(
    event: TravelAllowanceEvent,
    hourly: HourlyTerms | None,
    code: str,
    province: str | None,
) -> Decimal:
    """Return the hourly amount of the element ``code`` in ``province``.

    Returns:
        The amount of the worker's level on the day of the event.

    Raises:
        MissingRuleError: When the province has no table, or its table no amount
            for the level on the day.
    """
    level = "" if hourly is None else hourly.level_code or ""
    family = None if hourly is None else present(hourly.ccnl).meta.territorial_family
    tables = () if family is None else load_territorial_tables(family)
    table = table_for(tables, province or "")
    for element in () if table is None else table.elements:
        if element.code != code:
            continue
        series = element.amount_for(level)
        period = None if series is None else series.period_at(event.event_date)
        if period is not None and period.value is not None:
            return period.value
    msg = f"no amount of {code!r} for level {level!r} in the province {province}"
    raise MissingRuleError(
        msg, as_of=event.event_date, feature=_FEATURE, remediation=_REMEDY
    )
