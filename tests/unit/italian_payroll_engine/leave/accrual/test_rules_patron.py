"""The permit twelfths of the patron day (Logistica, mobile staff)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.accrual.patron.rules import PatronDay
from italian_payroll_engine.leave.accrual.rules import _patron
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.leave.accrual.models import AccrualFacts
    from italian_payroll_engine.leave.permit.models import PermitRules


def _permit() -> PermitRules:
    work = present(load_ccnl("logistica-trasporto-confetra-viaggiante").work_rules)
    return next(p for p in present(work.leave_rules).permits if p.patron_day)


@pytest.mark.parametrize(
    ("patron", "exact"),
    [(None, True), (PatronDay(None), True), (PatronDay(None, stated=False), False)],
    ids=["holiday_kept", "not_this_month", "day_unstated"],
)
def test_without_a_patron_day_nothing_accrues(
    patron: PatronDay | None, *, exact: bool
) -> None:
    """Only an unstated day leaves the balance inexact."""
    facts = cast("AccrualFacts", SimpleNamespace(patron=patron))

    assert _patron(_permit(), facts) == (Decimal(0), exact)


@pytest.mark.parametrize(("ratio", "twelfths"), [(None, 120), (Decimal("0.5"), 60)])
def test_the_month_of_the_patron_day_accrues_its_hours(
    ratio: Decimal | None, twelfths: int
) -> None:
    """10 hours, twelve twelfths each, scaled by a part-time ratio."""
    facts = SimpleNamespace(
        patron=PatronDay(date(2026, 3, 19)),
        headcount=20,
        last_day=date(2026, 3, 31),
        part_time_ratio=ratio,
    )

    result = _patron(_permit(), cast("AccrualFacts", facts))

    assert result == (Decimal(twelfths), True)
