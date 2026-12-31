"""Pay the trips at their agreed price, never under the flat trasferta.

Logistica, linee guida per forfettizzazione A (pp. 116-117): the agreed pay of
the trips holds the overtime and the flat trasferta of the days away.  The flat
trasferta is paid "anche nel caso in cui il totale dei compensi per viaggio,
diviso per le giornate di attività in trasferta, dia un importo giornaliero
inferiore": it is "il valore giornaliero minimo irriducibile".
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms

__all__ = ["trip_overtime"]

_ZERO = Decimal(0)


def trip_overtime(
    event: TravelAllowanceEvent, terms: TravelTerms | None, flat: Decimal
) -> Decimal:
    """Return the pay of the trips above the flat trasferta of their days.

    Args:
        event: The days away, with the agreed pay of their trips.
        terms: The travel rules of the CCNL.
        flat: The flat trasferta of all the days.

    Returns:
        The overtime the agreed pay holds, wholly taxable; zero when the
        event states no agreed pay or the flat trasferta reaches it.

    Raises:
        MissingRuleError: When the CCNL has no rule on the pay by the trip.
    """
    if event.trip_pay is None:
        return _ZERO
    rules = None if terms is None else terms.resolved(event.event_date)
    if rules is None or rules.trip_agreement is None:
        msg = "the CCNL has no sourced rule on the pay by the trip"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature="travel_allowance",
            remediation="State the overtime and the trasferta apart.",
        )
    return max(money(event.trip_pay) - flat, _ZERO)
