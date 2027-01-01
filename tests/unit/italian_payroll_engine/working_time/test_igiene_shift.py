"""Igiene ambientale: the shift allowance paid per turn on the base salary.

Art. 32 lett. g: 3.65% of the monthly base parametrale with the Sunday rest
moved, 2.45% with it, paid 1/22 a day on three shifts, 1/26 on four;
Appendix B (ex Assoambiente): 3.65% of the daily base, the monthly over 26.
Level C1 in March 2026: 2148.77.  Three shifts, rest moved, 10 days:
2148.77 x 0.0365 / 22 x 10 = 35.650 -> 35.65.  Four shifts, Sunday rest,
5 days: 2148.77 x 0.0245 / 26 x 5 = 10.124 -> 10.12.  Assoambiente, 4
days: 2148.77 x 0.0365 / 26 x 4 = 12.066 -> 12.07.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import ShiftWorkEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.inputs import ShiftKind
from italian_payroll_engine.working_time.supplement.models import SupplementBand
from italian_payroll_engine.working_time.supplement.turn.rules import shift_pay

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")


_DAY = date(2026, 3, 10)


def _band(divisor: int | None, **paid: bool) -> SupplementBand:
    return SupplementBand.model_validate({
        "code": "T",
        "description": "turn",
        "work": "day_shift",
        "rate": {
            "periods": [
                {"valid_from": "2025-01-01", "valid_until": None, "value": "0.0365"}
            ]
        },
        "per_shift": True,
        "shift_divisor": divisor,
        "hours_paid_apart": False,
        "provenance": {"status": "missing"},
        **paid,
    })


def test_a_fixed_amount_has_no_divisor() -> None:
    """The divisor shares a monthly base: over the turns or over the hours."""
    assert _band(156, per_shift=False).shift_divisor == 156
    with pytest.raises(ValidationError, match="divisor for a fixed amount"):
        _band(22, per_shift=False, fixed_per_hour=True)


def test_a_share_without_the_base_salary_is_not_derived() -> None:
    """No pay chain: the caller states the amount."""
    event = ShiftWorkEvent(_DAY, kind=ShiftKind.DAY, shifts=3)
    with pytest.raises(MissingRuleError, match="base salary"):
        shift_pay(
            event, _band(22), Decimal("0.0365"), HourlyTerms(), ("f", "shift_work")
        )
