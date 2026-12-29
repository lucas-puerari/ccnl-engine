"""The part of the INPS base of a run that is not the pay of its month."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.contribution.minimum_base.end.rules import with_end_pay
from italian_payroll_engine.event.total.handlers import _EventTotals

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
#: Events of 200.00, 30.00 of them a notice taxed apart.
_TOTALS = _EventTotals(
    inps_base=_D(200),
    tfr_base=_D(0),
    irpef_base=_D(0),
    fringe_value=_D(0),
    fringe_inps=_D(0),
    fringe_irpef=_D(0),
    substitute_base=_D(0),
    apart_inps_base=_D(30),
)


@dataclass(frozen=True)
class _Paid:
    """A payment that adds its amount to the INPS base."""

    amount: Decimal

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` with the amount.

        Returns:
            The totals.
        """
        return replace(totals, inps_base=totals.inps_base + self.amount)


@pytest.mark.parametrize(
    ("settlements", "closes", "end"),
    [
        ((), False, 0),
        (("thirteenth",), False, 95),
        ((), True, 47),
        (("thirteenth",), True, 142),
    ],
    ids=["month", "ratei-by-consent", "end-without-ratei", "end"],
)
def test_the_pay_beside_the_month(
    *, settlements: tuple[str, ...], closes: bool, end: int
) -> None:
    """Ratei 100 less 5 of the insurer, leave 17, notice 30.

    By consent 100 - 5 = 95; at the end 95 + 17 + 30 = 142, or 17 + 30 = 47.
    """
    ctx = cast(
        "RunContext",
        SimpleNamespace(settlements=settlements, closes_employment=closes),
    )
    totals = with_end_pay(
        ctx, _TOTALS, (_Paid(_D(100)), _Paid(_D(-5))), (_Paid(_D(17)),)
    )

    assert totals == replace(_TOTALS, end_inps_base=_D(end))


def test_the_ferie_withheld_at_the_end_are_no_pay_beside_the_month() -> None:
    """Ratei 100 and notice 30 less 400 of ferie in excess: nothing on top."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(settlements=("thirteenth",), closes_employment=True),
    )
    totals = with_end_pay(ctx, _TOTALS, (_Paid(_D(100)),), (_Paid(_D(-400)),))

    assert totals.end_inps_base == _D(0)
