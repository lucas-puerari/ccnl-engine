"""Commercio Confcommercio, operatori di vendita: notice and seniority steps.

Protocollo aggiuntivo per operatori di vendita, 2026 text:

- art. 19 (PDF p. 504): "a) fino a 5 anni di servizio compiuti: 30 giorni;
  b) oltre 5 anni e fino a 10 anni di servizio compiuti: 45 giorni; c)
  oltre 10 anni di servizio compiuti: 60 giorni", for dismissal and
  resignation, "dalla fine o dalla metà di ciascun mese";
- art. 14 (PDF pp. 499-500): ten three-yearly steps of 15.50 EUR for the
  I categoria and 14.46 for the II.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause

_CCNL = load_ccnl("commercio-confcommercio")
_RULES = None if _CCNL.work_rules is None else _CCNL.work_rules.notice


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
@pytest.mark.parametrize("level", ["OV1", "OV2"])
@pytest.mark.parametrize(("months", "days"), [(60, 30), (120, 45), (121, 60)])
def test_the_notice_of_art_19(
    cause: TerminationCause, level: str, months: int, days: int
) -> None:
    """Calendar days by completed years of service."""
    assert _RULES is not None
    band = _RULES.band(level, cause, months)

    assert band is not None
    assert (band.months, band.days, band.working_days) == (0, days, False)


@pytest.mark.census("commercio-confcommercio")
def test_the_seniority_steps_of_art_14() -> None:
    """Ten steps every 36 months, 15.50 and 14.46."""
    steps = _CCNL.parameters.seniority_increments
    assert steps is not None

    assert (steps.cadence_months, steps.maximum_count) == (36, 10)
    assert {
        level: steps.amount_by_level[level].periods[-1].value
        for level in ("OV1", "OV2")
    } == {"OV1": Decimal("15.50"), "OV2": Decimal("14.46")}
