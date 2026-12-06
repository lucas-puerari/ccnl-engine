"""The limitation path of a provincial allowance owed per hour worked."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.territorial.services import WORKED_HOURS_VARIANT, worked_hours_paths
from ccnl_engine.working_time.inputs import OvertimeEvent
from tests.mutation.ccnl_engine.territorial.builders import element, series, table

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

_FERIE = LeaveTakenEvent(date(2026, 3, 9), "ferie", Decimal(2))  # type: ignore[arg-type]
_PATH = frozenset({f"ccnl-test/{WORKED_HOURS_VARIANT}"})


def _ctx(
    *,
    worked_hours_only: bool = True,
    paid: tuple[str, ...] = ("ert",),
    events: tuple[Any, ...] = (_FERIE,),
    province: str | None = "IT-MO",
    family: str | None = "edilizia-industria",
) -> RunContext:
    ert = element(
        "ert",
        "monthly_allowance",
        value=series("16.42"),
        worked_hours_only=worked_hours_only,
    )
    tables = (table(ert),)
    meta = SimpleNamespace(ccnl_id="ccnl-test", territorial_family=family)
    level = SimpleNamespace(
        fixed_allowances=tuple(SimpleNamespace(code=c) for c in paid)
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=SimpleNamespace(meta=meta), level=level),
            request=SimpleNamespace(work_province=province, events=events),
            repo=SimpleNamespace(load_territorial_tables=lambda _family: tables),
        ),
    )


def test_a_paid_per_hour_allowance_in_a_month_of_ferie_is_a_path() -> None:
    """ERT paid, ferie taken: the CCNL's per-hour limitation is traversed."""
    assert worked_hours_paths(_ctx()) == _PATH


@pytest.mark.parametrize(
    "changes",
    [
        {"worked_hours_only": False},
        {"paid": ()},
        {"events": ()},
        {"province": "IT-RG"},
        {"province": None},
        {"family": None},
    ],
)
def test_no_path_otherwise(changes: dict[str, Any]) -> None:
    """A monthly element, no ERT paid, no absence, no table, no province."""
    assert worked_hours_paths(_ctx(**changes)) == frozenset()


def test_overtime_is_time_worked() -> None:
    """An overtime event alone is no absence."""
    overtime = cast("Any", object.__new__(OvertimeEvent))
    assert worked_hours_paths(_ctx(events=(overtime,))) == frozenset()
