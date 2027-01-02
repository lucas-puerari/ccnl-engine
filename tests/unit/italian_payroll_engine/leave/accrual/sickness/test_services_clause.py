"""The ferie reduction of a long sickness applies only under its clause (ABI)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.accrual.services import _sick_twelfths
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("ccnl_id", "removed"),
    [("bancari-abi", -1), ("commercio-confcommercio", 0)],
)
def test_the_seventh_whole_sick_month_removes_a_twelfth(
    ccnl_id: str, removed: int
) -> None:
    """Sick from January to July 2026."""
    rules = present(present(load_ccnl(ccnl_id).work_rules).leave_rules)
    episode = SicknessEpisode("e1", date(2026, 1, 1), date(2026, 7, 31))
    ctx = SimpleNamespace(
        request=SimpleNamespace(period_id=PeriodId(2026, 7), events=(episode,)),
        opening=SimpleNamespace(accrual=SimpleNamespace(sickness_episodes=())),
    )

    assert _sick_twelfths(cast("RunContext", ctx), rules) == Decimal(removed)
