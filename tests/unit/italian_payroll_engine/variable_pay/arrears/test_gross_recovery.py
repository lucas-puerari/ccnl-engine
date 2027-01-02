"""Direct checks for the same-tax-year gross recovery boundary."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.handlers import _gross_recovery
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_CTX = cast(
    "_EventHandlerCtx",
    SimpleNamespace(tax_year=2026, cp=CompetencePeriod(year=2026, month=3)),
)
_DAY = date(2026, 3, 10)
_FEB = PeriodId(2026, 2)


def test_earlier_month_reverses_the_stated_amount() -> None:
    """The signed effect is only the gross amount already paid."""
    event = ArrearsEvent(
        _DAY, Decimal(90), reference_period=_FEB, recover_overpayment=True
    )
    assert _gross_recovery(event, _CTX) == Decimal(-90)


@pytest.mark.parametrize(
    "event",
    [
        ArrearsEvent(_DAY, Decimal(90), recover_overpayment=True),
        ArrearsEvent(
            _DAY,
            Decimal(90),
            reference_period=PeriodId(2025, 12),
            recover_overpayment=True,
        ),
        ArrearsEvent(
            _DAY,
            Decimal(90),
            reference_period=PeriodId(2026, 3),
            recover_overpayment=True,
        ),
        ArrearsEvent(
            _DAY,
            Decimal(90),
            reference_period=PeriodId(2026, 4),
            recover_overpayment=True,
        ),
        ArrearsEvent(
            _DAY,
            Decimal(90),
            reference_period=_FEB,
            on_termination=True,
            recover_overpayment=True,
        ),
        ArrearsEvent(_DAY, Decimal(90), Decimal(0), _FEB, recover_overpayment=True),
        ArrearsEvent(
            _DAY,
            Decimal(90),
            reference_period=_FEB,
            unused_deductions=Decimal(0),
            recover_overpayment=True,
        ),
    ],
)
def test_recovery_rejects_mismatched_period_or_tax_treatment(
    event: ArrearsEvent,
) -> None:
    """The option neither amends a prior year nor runs separate taxation."""
    with pytest.raises(InvalidInputError, match="earlier month in this tax year"):
        _gross_recovery(event, _CTX)
