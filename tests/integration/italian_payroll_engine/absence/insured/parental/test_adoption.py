"""The parental leave of an adopted or fostered child, from its entry.

Art. 36 D.Lgs. 151/2001 (Normattiva, in force on 28 November 2026): the
leave of the adoptive and foster parents "entro quattordici anni
dall'ingresso del minore in famiglia, e comunque non oltre il
raggiungimento della maggiore età"; INPS circ. 95 of 26 May 2025, pp. 2 and 5:
the 80% "entro 6 anni dall'ingresso in famiglia del minore in caso di
adozione o di affidamento", and the cohorts by the child "nato o adottato,
affidato/collocato dal 1° gennaio 2025".

By hand, Autorimesse C4, February paid 2400.00 with 14 monthly payments:
RMGG (2400 + 2400 * 2 / 12) / 30 = 93.333333.  A child born on 1 January
2014 and adopted on 1 February 2025, 2-11 March 2026, nothing taken: the
entry of 2025 gives three months at 80% within six years of it, ten days
at 80%, 93.333333 * 8 = 746.67; the CCNL top-up to 80% (art. 68) adds
nothing.  The same child counted from its birth is past six: ten days at
30%, 280.00, and the top-up 93.333333 * 50% * 10 = 466.67.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.events import InpsSicknessBase
from tests.integration.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _amounts,
    _run,
)

_NOTHING = ParentalLeaveTaken(0, 0, 0)
_BORN = date(2014, 1, 1)
_ENTRY = date(2025, 2, 1)


def _leave(
    first: date = date(2026, 3, 2),
    last: date = date(2026, 3, 11),
    *,
    born: date = _BORN,
    entry: date | None = _ENTRY,
    taken: ParentalLeaveTaken = _NOTHING,
    end: date | None = None,
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        first,
        last,
        born,
        taken,
        end,
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        topped_up_days_before=0,
        entered_family_on=entry,
    )


@pytest.mark.census("autorimesse-ic35")
@pytest.mark.parametrize(
    ("entry", "inps", "top_up"),
    [(_ENTRY, "746.67", None), (None, "280.00", "466.67")],
    ids=["from-entry", "from-birth"],
)
def test_the_adopted_child_is_paid_from_its_entry(
    entry: date | None, inps: str, top_up: str | None
) -> None:
    """80% within six years of the entry; past six from the birth, 30%."""
    amounts = _amounts(
        _run(_leave(entry=entry), ccnl_id="autorimesse-ic35", level_code="C4")
    )
    assert amounts["maternity_item"] == ("inps", Decimal(inps))
    integration = amounts.get("absence_integration_item")
    assert integration == (None if top_up is None else ("intg", Decimal(top_up)))
