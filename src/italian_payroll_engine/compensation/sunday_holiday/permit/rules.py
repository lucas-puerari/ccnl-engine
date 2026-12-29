"""The holidays the worker takes as a paid permit in the place of the quota.

Cooperative sociali art. 60, for 4 November: "Su richiesta anticipata del
lavoratore", the additional pay gives way to a permit.  FISM art. 65: a 26th
"o, su richiesta del lavoratore, con permessi retribuiti".  Formazione
professionale art. 41 c. 1: "a richiesta del lavoratore, trasformate in
giornate di riposo compensativo o collocate nella Banca delle ore".

The day of permit keeps the month it is taken in whole: it needs no event.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )

__all__ = ["permit_days"]


def permit_days(
    clause: SundayHolidayPay | None,
    owed: Iterable[tuple[str, date]],
    stated: Iterable[str],
) -> list[tuple[str, date]]:
    """Return the holidays of ``owed`` the worker takes as a permit.

    Returns:
        Those whose code is ``stated``.

    Raises:
        InvalidInputError: When a stated code is not a holiday the run owes
            and the clause lets the worker swap.
    """
    allowed = () if clause is None else clause.permit_on_request
    swapped = {code: day for code, day in owed if code in allowed}
    codes = list(stated)
    refused = [code for code in codes if code not in swapped]
    if refused:
        listed = ", ".join(swapped) or "none"
        msg = (
            f"PeriodFacts.holidays_as_permit: {', '.join(refused)} is not a holiday "
            "the run owes a further day for and the CCNL lets the worker take as a "
            f"permit; in this run: {listed}"
        )
        raise InvalidInputError(
            msg, field="PeriodFacts.holidays_as_permit", feature="sunday_holiday"
        )
    return [(code, swapped[code]) for code in codes]
