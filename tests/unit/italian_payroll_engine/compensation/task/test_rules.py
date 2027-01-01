"""The tasks of the worker among the allowances of the level."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.task.rules import (
    defaulted_tasks,
    tasks_of,
    with_assigned_tasks,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WeeklyHours

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_DAY = date(2026, 1, 1)
_ID = "portieri-fabbricati-confedilizia"


def _request(
    level: str,
    tasks: dict[str, str] | None,
    hours: tuple[int | None, int | None] = (None, None),
) -> PeriodCalculationRequest:
    weekly, full = (None if h is None else WeeklyHours(Decimal(h)) for h in hours)
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            level_code=level,
            assigned_tasks=None
            if tasks is None
            else {c: Decimal(n) for c, n in tasks.items()},
            weekly_hours=weekly,
            full_time_weekly_hours=full,
        ),
    )


def _lines(
    level: str,
    tasks: dict[str, str] | None,
    at: str | None = None,
    ccnl_id: str = _ID,
) -> dict[str, Allowance]:
    ccnl = load_ccnl(ccnl_id)
    own = {a.code for a in ccnl.level_by_code(at or level).fixed_allowances}
    paid = with_assigned_tasks(ccnl, _request(level, tasks), _DAY)
    after = paid.level_by_code(at or level).fixed_allowances
    assert own <= {a.code for a in after}
    return {a.code: a for a in after if a.code not in own}


def _amounts(lines: dict[str, Allowance]) -> dict[str, str]:
    return {c: str(a.monthly.value_at(date.min)) for c, a in lines.items()}


def test_the_tasks_of_a_level_start_with_the_tables() -> None:
    """None the day before, at a level without prices or on another CCNL."""
    ccnl = load_ccnl(_ID)

    assert "lifts" in {t.code for t in tasks_of(ccnl, "A3", _DAY)}
    assert "on_call" not in {t.code for t in tasks_of(ccnl, "A3", _DAY)}
    assert tasks_of(ccnl, "A3", date(2025, 12, 31)) == ()
    assert tasks_of(ccnl, "C3", _DAY) == ()
    assert tasks_of(load_ccnl("commercio-confcommercio"), "4", _DAY) == ()


@pytest.mark.parametrize(
    ("tasks", "hours", "owed"),
    [
        (None, (None, None), ["on_call"]),
        ({"lifts": "1"}, (None, None), ["on_call"]),
        ({"on_call": "0"}, (None, None), []),
        (None, (45, 45), ["on_call"]),
        (None, (20, 45), []),
        (None, (20, None), ["on_call"]),
        (None, (None, 45), ["on_call"]),
    ],
)
def test_the_duty_of_the_full_time_contract_is_owed_unstated(
    tasks: dict[str, str] | None, hours: tuple[int | None, int | None], owed: list[str]
) -> None:
    """Not to a part time, nor when stated."""
    known = tasks_of(load_ccnl(_ID), "A4", _DAY)
    found = defaulted_tasks(_request("A4", tasks, hours), known)

    assert [t.code for t in found] == owed


def test_each_level_pays_the_task_at_its_own_price() -> None:
    """2.31 at A1 and 2.54 at A3, whichever is the level of the worker."""
    assert _amounts(_lines("A3", {"lifts": "2"})) == {"lifts": "5.08"}
    assert _amounts(_lines("A3", {"lifts": "2"}, at="A1")) == {"lifts": "4.62"}
    assert _amounts(_lines("A3", {"lifts": "2"}, at="C3")) == {}
    assert _amounts(_lines("A4", None)) == {"on_call": "12.52"}


def test_a_task_within_the_salary_or_of_no_unit_adds_no_line() -> None:
    """Fifty rooms, a zero, nothing stated, and the CCNL itself unchanged."""
    ccnl = load_ccnl(_ID)

    assert _lines("A3", {"cadastral_rooms": "50", "lifts": "0"}) == {}
    assert with_assigned_tasks(ccnl, _request("A3", {}), _DAY) is ccnl
    assert with_assigned_tasks(ccnl, _request("A3", None), _DAY) is ccnl


def test_an_hourly_task_excluded_by_the_agreement_stays_out_of_tfr() -> None:
    """The signed ASSIV art. 31 excludes the head-escort task from TFR."""
    lines = _lines(
        "4",
        {"escort_lead_hours": "8"},
        ccnl_id="vigilanza-privata-assiv",
    )
    assert _amounts(lines) == {"escort_lead_hours": "4.00"}
    assert not lines["escort_lead_hours"].tfr_relevant
    assert lines["escort_lead_hours"].months_per_year == 12


def test_the_line_of_a_task_carries_its_flags() -> None:
    """Out of the extra months, whole in a part time, never at a percentage."""
    lines = _lines("A3", {"lifts": "1", "boilers_gas": "2", "sums_collected": "1000"})
    lift, gas, sums = lines["lifts"], lines["boilers_gas"], lines["sums_collected"]

    assert _amounts(lines) == {
        "lifts": "2.54",
        "boilers_gas": "26.33",
        "sums_collected": "5.00",
    }
    assert (lift.months_per_year, gas.months_per_year) == (None, 12)
    assert (lift.part_time_proportionable, gas.part_time_proportionable) == (
        True,
        False,
    )
    assert (lift.absence_relevant, sums.absence_relevant) == (True, False)
    assert not lift.apprenticeship_pct_relevant
    assert lift.tfr_relevant
    assert lift.description.startswith("Ascensori o montacarichi")
    known = load_ccnl(_ID).parameters.task_allowances
    assert known is not None
    assert lift.provenance == known.provenance


@pytest.mark.parametrize(
    ("level", "tasks", "message"),
    [
        ("A3", {"pool": "1"}, f"^{_ID} pays no task 'pool' at level A3 .*, lifts, "),
        ("C3", {"lifts": "1"}, f"^{_ID} pays no task 'lifts' at level C3 .none.$"),
        ("A3", {"entrances": "7"}, r"\['entrances'\] is 7: the CCNL admits 6 at most$"),
        (
            "A3",
            {"lifts": "1.5"},
            r"^Employment.*\['lifts'\] is 1.5: the units are whole",
        ),
        (
            "A3",
            {"lifts": "1", "waste_moved_nearby": "2", "waste_moved_to_island": "2"},
            "names 'waste_moved_nearby' and 'waste_moved_to_island', which exclude",
        ),
    ],
)
def test_a_task_the_ccnl_does_not_pay_is_refused(
    level: str, tasks: dict[str, str], message: str
) -> None:
    """The error names the field, the feature and the CCNL."""
    with pytest.raises(InvalidInputError, match=message) as caught:
        _lines(level, tasks)

    error = caught.value
    assert (error.field, error.feature, error.ruleset) == (
        "Employment.assigned_tasks",
        "base_salary",
        _ID,
    )


def test_the_units_admitted_are_paid() -> None:
    """The most entrances, parts of a room or a euro, and a zero of a group."""
    tasks = {
        "entrances": "6",
        "cadastral_rooms": "62.5",
        "sums_collected": "0.5",
        "waste_moved_nearby": "0",
        "waste_moved_to_island": "2",
        "waste_bags": "2",
        "waste_bins_washed": "2",
    }

    assert _amounts(_lines("A3", tasks)) == {
        "cadastral_rooms": "0.97",
        "entrances": "160.57",
        "waste_bags": "1.00",
        "waste_bins_washed": "1.00",
        "waste_moved_to_island": "3.00",
    }


def test_another_ccnl_refuses_a_task() -> None:
    """Commercio has none; without one it is unchanged."""
    commercio = load_ccnl("commercio-confcommercio")

    assert with_assigned_tasks(commercio, _request("4", None), _DAY) is commercio
    with pytest.raises(InvalidInputError, match=r"at level 4 \(none\)$"):
        _lines("4", {"lifts": "1"}, ccnl_id="commercio-confcommercio")
