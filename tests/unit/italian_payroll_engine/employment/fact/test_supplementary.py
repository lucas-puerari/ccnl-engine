"""The deferred supplementary average is reported only when it is needed."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.fact.supplementary.rules import (
    supplementary_average_issue,
)
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("clause", "average", "events"),
    [
        (None, None, ("plain",)),
        (False, None, ("plain",)),
        (True, Decimal(0), ("plain",)),
        (True, Decimal("8.49"), ("plain",)),
        (True, None, ()),
        (True, None, ("weekday",)),
        (True, None, ("premium",)),
        (True, None, ("other", "premium")),
    ],
)
def test_no_notice_without_an_unstated_deferred_election(
    clause: bool | None, average: Decimal | None, events: tuple[str, ...]
) -> None:
    """No clause, explicit zero, other work or an immediate premium is exempt."""
    plain = OvertimeEvent(
        date(2026, 4, 8),
        Decimal(1),
        kind=OvertimeKind.SUPPLEMENTARY,
        multiplier=Decimal("1.00"),
    )
    by_name = {
        "plain": plain,
        "weekday": OvertimeEvent(date(2026, 4, 8), Decimal(1), multiplier=Decimal(1)),
        "premium": OvertimeEvent(
            date(2026, 4, 8),
            Decimal(1),
            kind=OvertimeKind.SUPPLEMENTARY,
            multiplier=Decimal("1.38"),
        ),
        "other": SimpleNamespace(),
    }
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    work_rules=None
                    if clause is None
                    else SimpleNamespace(
                        deferred_supplementary_work=object() if clause else None
                    )
                )
            ),
            request=SimpleNamespace(
                supplementary_average=average,
                events=tuple(by_name[name] for name in events),
            ),
        ),
    )
    assert supplementary_average_issue(ctx) is None
