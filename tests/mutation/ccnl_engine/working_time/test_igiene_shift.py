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

from ccnl_engine.errors import InvalidInputError, MissingRuleError
from ccnl_engine.event.facade import ShiftWorkEvent
from ccnl_engine.working_time.hourly.policies import HourlyTerms
from ccnl_engine.working_time.inputs import ShiftKind
from ccnl_engine.working_time.supplement.models import SupplementBand
from ccnl_engine.working_time.supplement.turn import shift_pay
from tests.mutation.ccnl_engine.variable_pay.travel.test_handlers import _run

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")


_DAY = date(2026, 3, 10)
_CCNL = ("igiene-ambientale-utilitalia", "C1")


def _amount(event: ShiftWorkEvent) -> Decimal:
    result = _run(event, ccnl=_CCNL)
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "shift_work" and d.reason_code == "ccnl_supplement_applied"
    )
    assert decision.amount is not None
    return decision.amount


@pytest.mark.parametrize(
    ("service", "kind", "shifts", "amount"),
    [
        ("rotating_three_shifts", ShiftKind.DAY, 10, "35.65"),
        ("rotating_three_shifts", ShiftKind.NIGHT, 10, "35.65"),
        ("rotating_four_shifts_sunday_rest", ShiftKind.DAY, 5, "10.12"),
        ("continuous_cycle_assoambiente", ShiftKind.NIGHT, 4, "12.07"),
    ],
)
def test_a_share_of_the_base_salary_for_each_turn(
    service: str, kind: ShiftKind, shifts: int, amount: str
) -> None:
    """The rate of the regime over its divisor, for each day of shift."""
    event = ShiftWorkEvent(_DAY, kind=kind, shifts=shifts, service=service)
    assert _amount(event) == Decimal(amount)


def test_the_regime_must_be_stated() -> None:
    """Four regimes and the Assoambiente one: the event names its own."""
    event = ShiftWorkEvent(_DAY, kind=ShiftKind.DAY, shifts=3)
    with pytest.raises(InvalidInputError, match="service"):
        _run(event, ccnl=_CCNL)


def _band(divisor: int | None, *, per_shift: bool = True) -> SupplementBand:
    return SupplementBand.model_validate({
        "code": "T",
        "description": "turn",
        "work": "day_shift",
        "rate": {
            "periods": [
                {"valid_from": "2025-01-01", "valid_until": None, "value": "0.0365"}
            ]
        },
        "per_shift": per_shift,
        "shift_divisor": divisor,
        "hours_paid_apart": False,
        "provenance": {"status": "missing"},
    })


def test_a_divisor_needs_a_band_paid_per_turn() -> None:
    """The divisor shares a monthly base over the turns."""
    with pytest.raises(ValidationError, match="shift_divisor"):
        _band(22, per_shift=False)


def test_a_share_without_the_base_salary_is_not_derived() -> None:
    """No pay chain: the caller states the amount."""
    event = ShiftWorkEvent(_DAY, kind=ShiftKind.DAY, shifts=3)
    with pytest.raises(MissingRuleError, match="base salary"):
        shift_pay(
            event, _band(22), Decimal("0.0365"), HourlyTerms(), ("f", "shift_work")
        )
