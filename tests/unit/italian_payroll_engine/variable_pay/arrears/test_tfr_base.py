"""The arrears in the TFR base (art. 2120 c. 2 c.c.).

"Salvo diversa previsione dei contratti collettivi la retribuzione annua, ai fini
del comma precedente, comprende tutte le somme [...] corrisposte in dipendenza del
rapporto di lavoro, a titolo non occasionale e con esclusione di quanto è
corrisposto a titolo di rimborso spese."

2000.00 of arrears add 2000.00 / 13.5 = 148.15 to the quota, less the 0.50% on the
INPS base they enter, 10.00 (L. 297/1982 art. 3): 138.15.  Out of the TFR base they
only take the 10.00 off, because the contribution is due on them all the same.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import ArrearsEvent
from tests.integration.italian_payroll_engine.period.services.test_variable_events_financial import (  # noqa: E501
    _MONTH,
    _YEAR,
)


def test_the_arrears_are_in_the_base_when_nothing_is_said() -> None:
    """The default is the rule of the law."""
    assert ArrearsEvent(date(_YEAR, _MONTH, 28), Decimal(1)).in_tfr_base is True


def test_the_switch_is_a_bool() -> None:
    """A word is refused."""
    with pytest.raises(InvalidInputError, match="in_tfr_base"):
        ArrearsEvent(
            event_date=date(_YEAR, _MONTH, 28),
            amount=Decimal(1),
            in_tfr_base="no",  # type: ignore[arg-type]
        )
