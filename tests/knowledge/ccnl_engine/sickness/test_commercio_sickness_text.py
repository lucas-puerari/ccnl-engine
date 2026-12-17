"""Commercio Confcommercio arts. 190 and 191, sickness in the 2026 text.

PDF pp. 208-209:

- comporto of 180 days "in un anno solare" (art. 190);
- the employer tops the INPS indemnity up to 100% of the net daily pay for
  the three days of carenza, 75% for days 4 to 20, 100% from day 21
  (art. 191 b);
- the carenza paid at 100% for the first two events of the calendar year,
  66% for the third, 50% for the fourth, none from the fifth (art. 191,
  second paragraph).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("commercio-confcommercio").work_rules
_RULES = None if _WORK is None else _WORK.sickness_rules


@pytest.mark.census("commercio-confcommercio")
def test_the_comporto_of_art_190() -> None:
    """180 days in the calendar year."""
    assert _RULES is not None
    assert (_RULES.max_duration_days, _RULES.comporto_calendar_year) == (180, True)


@pytest.mark.census("commercio-confcommercio")
def test_the_measures_of_art_191() -> None:
    """100% carenza, 75% days 4-20, 100% from day 21, of the net daily pay."""
    assert _RULES is not None
    bands = [(b.day_from, b.day_until, b.integration_rate) for b in _RULES.day_bands]

    assert _RULES.carenza_integration_rate == Decimal(1)
    assert bands == [(4, 21, Decimal("0.75")), (21, None, Decimal(1))]
    assert _RULES.net_basis is True


@pytest.mark.census("commercio-confcommercio")
def test_the_carenza_by_event_of_art_191() -> None:
    """66% for the third event, 50% for the fourth, none from the fifth."""
    assert _RULES is not None
    by_event = _RULES.carenza_by_event

    assert by_event is not None
    assert by_event.from_event == 3
    assert list(by_event.rates) == [Decimal("0.66"), Decimal("0.50"), Decimal(0)]
