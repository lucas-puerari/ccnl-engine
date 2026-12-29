"""Proprietari di fabbricati: the allowances of the tasks on the building.

Agreement of 30 October 2025, Tables A (A3, A4), A-bis (A1, A2, A5), A-ter (A6,
A7), A-quater (A8, A9) and D, PDF pp. 2-9, 12 and 13; arts. 114, 115, 118 and 121,
pp. 71-74.  By hand, March 2026:

- 126 rooms, 76 beyond 50: seven tens and a fraction of 6, above 5, so eight:
  7.76, 7.04, 7.44, 7.68; 55 rooms pay nothing, 56 one step.
- 3 lifts 7.62, 6.93, 7.29, 7.62; 4 stairs, three beyond the first, 9.72, 8.82,
  9.30, 9.72; 2 switchboards 4.38, 3.98, 4.20, 4.38; 2 offices 5.78, 5.26, 5.54,
  5.78.
- 4 entrances: 53.53 + 2 x 26.76 = 107.05; 48.19 + 48.18 = 96.37; 51.04 + 51.04
  = 102.08; 53.90 + 53.90 = 107.80.
- 9 floors, four from the sixth: 15.92.  A yard above 300 square metres pays its
  whole area: 426 are eight fifties and 26, above 25, nine steps of 0.97, 8.73;
  425, eight, 7.76.  250 of green, above 100: five, 4.85; watered by a machine
  2.425, 2.43.
- 0.50% of 12,345.60 collected: 61.73.
- Boilers: coal 48.34, two in a room 72.51, 48.29 and 72.44 (72.435) for A8 and A9;
  gas oil 30.64 and 45.96, 30.61 and 45.92; gas 17.55 and 26.33, 17.53 and 26.30; hot
  water alone 14.15 whatever their number.
- 30 units: registered mail 18.90 and 26.40, with parcels 33.00 and 42.00; bags
  15.00, bins 15.00, moved nearby 30.00, to the island 45.00.
- Lifts to unblock, one to five: 3.13, 4.38, 5.64, 6.89, 8.14; seven, 8.14.
- Gate 6.26 to open and 6.26 to close; on call 12.52; keys of 2 flats 30.00; a D1
  in a commercial building 58.64.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    IndividualElement,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_TASK_CODES = {"assigned_tasks_unstated", "assigned_task_by_default"}


def _run(
    level: str,
    tasks: dict[str, str] | None,
    *events: OvertimeEvent,
    run: PayrollRun | None = None,
    **worker: object,
) -> PeriodResult:
    stated = None if tasks is None else {c: Decimal(n) for c, n in tasks.items()}
    return commercio_run(
        *events,
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(1)),
        assigned_tasks=stated,
        run=run,
        month=run.month if run else 3,
        facts=None,
        **worker,
    )


def _paid(result: PeriodResult) -> dict[str, str]:
    """Return the tasks paid.

    Returns:
        The amount of each allowance whose code is a task's, lower case.
    """
    return {
        code: str(item.amount)
        for item in result.pay_items
        if item.item_id.startswith("allowance_")
        and (code := item.item_id.split("_", 1)[1].rsplit("_", 1)[0]).islower()
    }


@pytest.mark.parametrize(
    ("task", "units", "amounts"),
    [
        ("cadastral_rooms", "126", ("7.76", "7.04", "7.44", "7.68")),
        ("lifts", "3", ("7.62", "6.93", "7.29", "7.62")),
        ("stairs", "4", ("9.72", "8.82", "9.30", "9.72")),
        ("intercom_switchboards", "2", ("4.38", "3.98", "4.20", "4.38")),
        ("office_flats", "2", ("5.78", "5.26", "5.54", "5.78")),
        ("entrances", "4", ("107.05", "96.37", "102.08", "107.80")),
    ],
)
def test_each_profile_has_its_column(
    task: str, units: str, amounts: tuple[str, ...]
) -> None:
    """A3, A1, A6 and A8, one for each of the four tables."""
    paid = [_paid(_run(level, {task: units})) for level in ("A3", "A1", "A6", "A8")]

    assert paid == [{task: amount} for amount in amounts]


@pytest.mark.parametrize(
    ("level", "task", "units", "amount"),
    [
        ("A3", "cadastral_rooms", "56", "0.97"),
        ("A3", "floors_cleaned", "9", "15.92"),
        ("A5", "floors_cleaned", "9", "15.92"),
        ("A5", "yard_square_metres", "426", "8.73"),
        ("A5", "yard_square_metres", "425", "7.76"),
        ("A5", "yard_square_metres", "301", "5.82"),
        ("A3", "green_square_metres", "250", "4.85"),
        ("A3", "green_square_metres_machine_watered", "250", "2.43"),
        ("A6", "sums_collected", "12345.60", "61.73"),
        ("A3", "boilers_coal", "1", "48.34"),
        ("A1", "boilers_coal", "2", "72.51"),
        ("A8", "boilers_coal", "1", "48.29"),
        ("A8", "boilers_coal", "2", "72.44"),
        ("A3", "boilers_gas_oil", "2", "45.96"),
        ("A8", "boilers_gas_oil", "2", "45.92"),
        ("A3", "boilers_gas", "2", "26.33"),
        ("A8", "boilers_gas", "2", "26.30"),
        ("A8", "boilers_hot_water", "3", "14.15"),
        ("A6", "registered_mail_homes", "30", "18.90"),
        ("D3", "registered_mail_offices", "30", "26.40"),
        ("B5", "mail_and_parcels_homes", "30", "33.00"),
        ("A1", "mail_and_parcels_offices", "30", "42.00"),
        ("B1", "waste_bags", "30", "15.00"),
        ("A6", "waste_bins_washed", "30", "15.00"),
        ("D3", "waste_moved_nearby", "30", "30.00"),
        ("A1", "waste_moved_to_island", "30", "45.00"),
        ("A3", "lifts_rescue", "1", "3.13"),
        ("A3", "lifts_rescue", "2", "4.38"),
        ("A1", "lifts_rescue", "3", "5.64"),
        ("A8", "lifts_rescue", "4", "6.89"),
        ("A3", "lifts_rescue", "7", "8.14"),
        ("D3", "flats_with_keys", "2", "30.00"),
        ("D1", "commercial_building", "1", "58.64"),
    ],
)
def test_the_units_of_a_task_pay_the_amount_of_the_table(
    level: str, task: str, units: str, amount: str
) -> None:
    """One task alone, in March 2026."""
    assert _paid(_run(level, {task: units})) == {task: amount}


def test_what_the_tables_leave_out_is_within_the_salary() -> None:
    """A fraction of five rooms, five floors, areas not above the size."""
    tasks = {
        "cadastral_rooms": "55",
        "floors_cleaned": "5",
        "yard_square_metres": "300",
        "green_square_metres": "100",
    }

    assert _paid(_run("A3", tasks)) == {}


@pytest.mark.parametrize(
    ("level", "task", "units"),
    [
        ("A6", "boilers_gas", "1"),
        ("A6", "lifts_rescue", "1"),
        ("A8", "floors_cleaned", "9"),
        ("A1", "yard_square_metres", "400"),
        ("A3", "gate_opening", "1"),
        ("A3", "on_call", "1"),
        ("B1", "registered_mail_homes", "30"),
        ("D1", "waste_bags", "30"),
        ("C3", "lifts", "1"),
        ("A3", "swimming_pool", "1"),
        ("A3", "entrances", "7"),
        ("A3", "boilers_gas", "3"),
        ("A3", "lifts", "1.5"),
    ],
)
def test_a_task_the_tables_do_not_pay_is_refused(
    level: str, task: str, units: str
) -> None:
    """An empty column, an unknown code and units no building has."""
    with pytest.raises(InvalidInputError, match=task):
        _run(level, {task: units})


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("waste_moved_nearby", "waste_moved_to_island"),
        ("registered_mail_homes", "mail_and_parcels_offices"),
        ("green_square_metres", "green_square_metres_machine_watered"),
        ("boilers_hot_water", "boilers_gas"),
    ],
)
def test_two_tasks_that_exclude_each_other_are_refused(one: str, other: str) -> None:
    """Art. 118 c. 2: "alternative fra di loro"; a zero is no task."""
    with pytest.raises(InvalidInputError, match="exclude each other"):
        _run("A3", {one: "2", other: "2"})

    assert set(_paid(_run("A3", {one: "200", other: "0"}))) <= {one}


def test_the_on_call_duty_is_part_of_the_full_time_contract() -> None:
    """Art. 46 c. 1: owed to a full-time porter with lodging, zero leaves it out."""
    unstated, stated = _run("A4", None), _run("A4", {"lifts": "1"})

    assert _paid(unstated) == {"on_call": "12.52"}
    assert _paid(stated) == {"lifts": "2.54", "on_call": "12.52"}
    assert _paid(_run("A4", {"on_call": "0"})) == {}
    codes = {i.code: i.blocks for i in unstated.issues if i.code in _TASK_CODES}
    assert codes == dict.fromkeys(_TASK_CODES, False)


def test_the_gate_is_paid_to_a_porter_with_lodging() -> None:
    """Art. 43 c. 7: 6.26 to open and 6.26 to close."""
    paid = _paid(_run("A9", {"gate_opening": "1", "gate_closing": "1", "on_call": "1"}))

    assert paid == {"gate_opening": "6.26", "gate_closing": "6.26", "on_call": "12.52"}


def test_a_part_time_keeps_whole_the_tasks_of_article_121() -> None:
    """Half time: the lifts and the entrance halve, the yard and the waste do not.

    2.54 / 2 = 1.27; 53.53 / 2 = 26.765, 26.77; no on-call duty.
    """
    tasks = {
        "lifts": "1",
        "entrances": "2",
        "yard_square_metres": "400",
        "waste_bags": "30",
    }
    result = _run(
        "A4",
        tasks,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert _paid(result) == {
        "lifts": "1.27",
        "entrances": "26.77",
        "yard_square_metres": "7.76",
        "waste_bags": "15.00",
    }


def test_the_thirteenth_counts_the_continuous_tasks() -> None:
    """The lifts and the collection, not the boilers: 1,379.32 + 2.54 + 50.00."""
    tasks = {"lifts": "1", "sums_collected": "10000", "boilers_gas": "1"}
    result = _run("A3", tasks, run=PayrollRun.thirteenth(2026, 12))

    assert _paid(result) == {"lifts": "2.54", "sums_collected": "50.00"}
    assert result.period_gross == Decimal("1431.86")


def test_the_hourly_pay_counts_the_continuous_tasks() -> None:
    """Art. 117 c. 2: an hour of (1,379.32 + 53.53) / 195 = 7.3479 at 15%, 8.45.

    The boiler is out of it as it is out of the 13th.
    """
    hour = OvertimeEvent(
        date(2026, 3, 10), Decimal(1), None, daily_hours_before=Decimal(8)
    )
    result = _run("A3", {"entrances": "2", "boilers_coal": "1"}, hour)

    paid = {i.item_id: i.amount for i in result.pay_items}
    assert paid["2026-03-regular_evt0"] == Decimal("8.45")


def test_an_apprentice_is_paid_the_tasks_whole() -> None:
    """Art. 36 c. 6: the percentage is "sul salario conglobato"."""
    result = _run("D3", {"waste_bags": "30"}, contract_type=Apprentice(6))

    assert _paid(result) == {"waste_bags": "15.00"}


def test_what_a_run_says_of_the_tasks() -> None:
    """Unstated, beside an individual element, and at a level without tasks."""
    extra = IndividualElement("superminimo", Decimal(50))

    def codes(
        level: str,
        tasks: dict[str, str] | None,
        elements: tuple[IndividualElement, ...] = (),
    ) -> set[str]:
        issues = _run(level, tasks, individual_elements=elements).issues
        return {i.code for i in issues if i.code.startswith("assigned_task")}

    assert codes("A3", None) == {"assigned_tasks_unstated"}
    assert codes("A3", None, elements=(extra,)) == {"assigned_tasks_unstated"}
    assert codes("A3", {"lifts": "1"}, elements=(extra,)) == {
        "assigned_tasks_beside_individual_elements"
    }
    assert codes("A4", None, elements=(extra,)) == {
        "assigned_tasks_unstated",
        "assigned_task_by_default",
        "assigned_tasks_beside_individual_elements",
    }
    assert codes("A3", {}) == set()
    assert codes("C3", None) == set()
