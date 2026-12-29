"""Art. 114(2-5), signed PDF p. 269, and hourly formula p. 271.

At 3A1 from March 2026 the signed monthly minimum is EUR 2,742.34;
204.92 is the contractual hourly divisor. Fifty ordinary hours are
50 * 2,742.34 / 204.92 = EUR 669.12. Paid at 25% they are EUR 836.41.
The first fifty weekday hours take rest, the next fifty allow an election,
and the final fifty after hour 100 are paid in cash.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def _hours(before: int, *, banked: bool, hours: int = 50) -> OvertimeEvent:
    return OvertimeEvent(
        date(2026, 3, 10),
        Decimal(hours),
        banked=banked,
        annual_overtime_hours_before=Decimal(before),
    )


def test_first_fifty_hours_go_to_rest_without_cash() -> None:
    """The signed first fifty are flexibility, not paid overtime."""
    result = _run("3A1", PayrollRun.regular(2026, 3), _hours(0, banked=True))
    assert result.period_gross == Decimal("2742.34")
    assert (
        result.closing_state.accrual.leave.balance(
            LeaveBucket.BANCA_ORE, 2026
        ).residual_twelfths
        == 600
    )
    with pytest.raises(InvalidInputError):
        _run("3A1", PayrollRun.regular(2026, 3), _hours(0, banked=False))


def test_middle_tier_election_and_first_tier_night_exception() -> None:
    """Art. 114(3-4): hour 51 may be paid; night hour 1 may be paid."""
    middle = _run("3A1", PayrollRun.regular(2026, 3), _hours(50, banked=False, hours=1))
    assert middle.period_gross == Decimal("2759.07")
    night = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(1),
            kind=OvertimeKind.NIGHT,
            annual_overtime_hours_before=Decimal(0),
        ),
    )
    assert night.period_gross == Decimal("2763.08")


def test_final_fifty_hours_are_paid_and_cannot_be_banked() -> None:
    """Hours 101 to 150 earn 50 * 2,742.34 / 204.92 * 1.25."""
    result = _run("3A1", PayrollRun.regular(2026, 3), _hours(100, banked=False))
    overtime = sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    )
    assert overtime == Decimal("836.41")
    with pytest.raises(InvalidInputError):
        _run("3A1", PayrollRun.regular(2026, 3), _hours(100, banked=True))
    with pytest.raises(InvalidInputError):
        _run("3A1", PayrollRun.regular(2026, 3), _hours(150, banked=False, hours=1))
