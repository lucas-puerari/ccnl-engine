"""Commercio Confcommercio arts. 161 and 162, leave in the 2026 text.

- art. 161 (PDF pp. 185-186): 32 hours for the four abolished holidays;
  56 more hours, 72 in a firm of more than 15 employees; for a worker
  hired after 1 March 2011 those further hours count 50% after two years
  and 100% after four; hours not taken by 30 June of the next year lapse
  and are paid;
- art. 162 (PDF p. 186): 26 working days of ferie, the indemnity for the
  ferie left at the monthly pay over 26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.types import LeaveBucket

_WORK = load_ccnl("commercio-confcommercio").work_rules
_RULES = None if _WORK is None else _WORK.leave_rules


@pytest.mark.census("commercio-confcommercio")
def test_the_ferie_of_art_162() -> None:
    """26 working days, paid at 1/26 of the month when left at the end."""
    assert _RULES is not None
    assert _RULES.default_annual_days == Decimal(26)
    assert _RULES.termination is not None
    assert _RULES.termination.ferie_divisor == Decimal(26)


@pytest.mark.census("commercio-confcommercio")
def test_the_permits_of_art_161() -> None:
    """32 hours of ex festività, 56 or 72 of ROL with the ramp from 2011."""
    assert _RULES is not None
    permits = {p.bucket: p for p in _RULES.permits}
    rol = permits[LeaveBucket.ROL]
    ramp = rol.ramp

    assert [h.hours for h in permits[LeaveBucket.EX_FESTIVITA].annual_hours] == [
        Decimal(32)
    ]
    assert [
        (h.hours, h.headcount_above) for h in rol.annual_hours if not h.subsectors
    ] == [
        (Decimal(56), None),
        (Decimal(72), 15),
    ]
    assert ramp is not None
    assert ramp.hired_after == date(2011, 3, 1)
    assert [(s.service_months_min, s.share) for s in ramp.steps] == [
        (0, Decimal(0)),
        (24, Decimal("0.5")),
        (48, Decimal(1)),
    ]
    assert _RULES.permit_deadline is not None
    assert _RULES.permit_deadline.carry_until_month == 6
