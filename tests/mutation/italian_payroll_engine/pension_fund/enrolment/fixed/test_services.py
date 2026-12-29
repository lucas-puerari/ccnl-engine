"""The share of the fixed amount of a member that a run owes.

Fopen on the CCNL Elettrici, a round 24.00 EUR a month: half for 19 hours of
38, 6/12 for six ratei, 36.00 for a termination that settles six more.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.pension_fund.enrolment.fixed.services import fixed_share
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_FUND = load_ccnl("elettrico-elettricita-futura").parameters.employer_funds[0]
_MONTHLY = Decimal("24.00")


def _ctx(
    kind: RunKind = RunKind.REGULAR,
    hours: int | None = None,
    full: int | None = 38,
    ratei: int | None = None,
    settled: tuple[int, ...] = (),
) -> RunContext:
    def weekly(value: int | None) -> WeeklyHours | None:
        return None if value is None else WeeklyHours(Decimal(value))

    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                weekly_hours=weekly(hours), full_time_weekly_hours=weekly(full)
            ),
            run_kind=kind,
            accrual=None if ratei is None else SimpleNamespace(months=ratei),
            settlements=tuple(SimpleNamespace(months=m) for m in settled),
        ),
    )


@pytest.mark.parametrize(
    ("ctx", "owed"),
    [
        (_ctx(), "24.00"),
        (_ctx(hours=19), "12.00"),
        (_ctx(hours=40), "24.00"),
        (_ctx(hours=19, full=None), "24.00"),
        (_ctx(RunKind.THIRTEENTH, ratei=6), "12.00"),
        (_ctx(RunKind.FOURTEENTH, hours=19, ratei=6), "6.00"),
        (_ctx(RunKind.THIRTEENTH), "0"),
        (_ctx(RunKind.TERMINATION, settled=(6,)), "36.00"),
        (_ctx(RunKind.TERMINATION, settled=(6, 3)), "42.00"),
        (_ctx(RunKind.ADJUSTMENT), "0"),
    ],
    ids=[
        "month",
        "part_time",
        "more_than_full_time",
        "full_time_not_stated",
        "thirteenth",
        "fourteenth_part_time",
        "no_accrual",
        "termination",
        "two_settlements",
        "adjustment",
    ],
)
def test_share_of_the_run(ctx: RunContext, owed: str) -> None:
    """Whole in a month, the ratei in an extra month, nothing elsewhere."""
    assert fixed_share(ctx, _FUND, _MONTHLY) == Decimal(owed)


def test_a_fund_without_the_proportion_owes_it_whole() -> None:
    """Previambiente: no part-time share."""
    fund = _FUND.model_copy(update={"enrolled_proportional": False})
    assert fixed_share(_ctx(hours=19), fund, _MONTHLY) == _MONTHLY
