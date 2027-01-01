"""A sum paid once because of the termination (art. 17 c. 1 lett. a TUIR).

Federturismo Allegato 9: the ratei of the premio di anzianità on a
termination.  Stated as ArrearsEvent with ``on_termination``: taxed
separately at the caller's rate of the TFR (art. 19 c. 2), whatever year
it refers to, and in the INPS and TFR bases (maintainer's decision of
2026-11-29).  2000.00 less 189.80 of employee INPS, "al netto dei
contributi obbligatori dovuti per legge" (art. 19 c. 2, Normattiva page sha256
ca9ea75d4b71973f9fc061cd2eb475edd99c4b2218908184457d19738fd6a2d6), at 23%:
416.35.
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


def test_on_termination_is_a_bool() -> None:
    """A non-bool flag is refused."""
    with pytest.raises(InvalidInputError, match="on_termination"):
        ArrearsEvent(
            event_date=date(_YEAR, _MONTH, 28),
            amount=Decimal(1),
            on_termination="yes",  # type: ignore[arg-type]
        )
