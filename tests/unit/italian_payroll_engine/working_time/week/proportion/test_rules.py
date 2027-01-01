"""The scatti of every table and the permits in the share of a longer week."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.working_time.week.divisor.rules import WeekDivisor
from italian_payroll_engine.working_time.week.proportion.rules import (
    proportional_element,
    proportional_increments,
    proportional_permits,
)
from italian_payroll_engine.working_time.week.rules import with_week_divisor

_SHARE = Decimal("1.2")


def test_every_table_of_increments_is_scaled() -> None:
    """The C3 amount 29.64 x 1.2 = 35.57 in the level, category and role tables."""
    flat = load_ccnl("metalmeccanico-federmeccanica").parameters.seniority_increments
    operaio = WorkerCategory.OPERAIO
    increments = flat.model_copy(
        update={
            "amount_by_level_by_category": {operaio: flat.amount_by_level},
            "amount_by_level_by_role": {"r": flat.amount_by_level},
        }
    )

    scaled = proportional_increments(increments, _SHARE)

    for table in (
        scaled.amount_by_level,
        scaled.amount_by_level_by_category[operaio],
        scaled.amount_by_level_by_role["r"],
    ):
        assert set(table) == set(flat.amount_by_level)
        assert [p.value for p in table["C3"].periods] == [Decimal("35.57")]
    assert scaled.maximum_count == flat.maximum_count


def test_annual_and_extra_permits_are_scaled() -> None:
    """104 and 124 hours become 124.8 and 148.8, the extra 8 and 4 9.6 and 4.8."""
    rules = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert rules is not None
    assert rules.leave_rules is not None

    (permit,) = proportional_permits(rules.leave_rules, _SHARE).permits

    assert [h.hours for h in permit.annual_hours] == [
        Decimal("124.8"),
        Decimal("148.8"),
    ]
    assert [str(h.hours) for h in permit.seniority_hours] == ["9.6", "48.0"]
    assert {h.hours for h in permit.extra_hours} == {Decimal("9.6"), Decimal("4.8")}


def test_every_amount_of_the_element_is_scaled() -> None:
    """485, the floor 200, the end 650 and a welfare of 140, all times 1.2."""
    flat = load_ccnl("metalmeccanico-federmeccanica").parameters.equalisation_element
    assert flat is not None
    full = flat.model_copy(
        update={
            "floor": Decimal(200),
            "taper_until": Decimal(650),
            "welfare_yearly": Decimal(140),
        }
    )
    by_level = flat.model_copy(
        update={"yearly": None, "yearly_by_level": {"C3": Decimal(158)}}
    )

    longer = proportional_element(full, _SHARE)
    of_level = proportional_element(by_level, _SHARE)

    assert (longer.yearly, longer.floor) == (Decimal(582), Decimal(240))
    assert (longer.taper_until, longer.welfare_yearly) == (Decimal(780), Decimal(168))
    assert (of_level.yearly, of_level.floor) == (None, None)
    assert of_level.yearly_by_level == {"C3": Decimal("189.60")}


def test_the_week_scales_each_element_of_the_ccnl() -> None:
    """The element and the additional ones; a CCNL without one keeps none."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    element = ccnl.parameters.equalisation_element
    assert element is not None
    week = WeeklyHours(Decimal(44))
    update = {"equalisation_element": None, "equalisation_elements": (element,)}
    other = ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update=update)}
    )

    one = with_week_divisor(ccnl, week).parameters
    more = with_week_divisor(other, week).parameters

    assert one.equalisation_element is not None
    assert one.equalisation_element.yearly == Decimal("533.50")
    assert one.equalisation_elements == ()
    assert more.equalisation_element is None
    assert [e.yearly for e in more.equalisation_elements] == [Decimal("533.50")]


def test_the_figure_of_a_role_is_scaled() -> None:
    """Turismo art. 114 c. 5: 116 hours become 139.2; no CCNL has both rules."""
    rules = load_ccnl("turismo-federalberghi").work_rules
    assert rules is not None
    assert rules.leave_rules is not None
    raised = [p for p in rules.leave_rules.permits if p.raises]
    assert [r.hours for p in raised for r in p.raises] == [Decimal(116)]

    longer = proportional_permits(rules.leave_rules, _SHARE)

    found = [r.hours for p in longer.permits for r in p.raises]
    assert found == [Decimal("139.2")]


def test_a_week_without_direct_proportion_keeps_scatti_and_permits() -> None:
    """Laterizi art. 68 scales the monthly pay only."""
    ccnl = load_ccnl("laterizi-industria-f021")
    longer = with_week_divisor(ccnl, WeeklyHours(Decimal(50)))
    assert longer.levels != ccnl.levels
    assert longer.parameters.seniority_increments == (
        ccnl.parameters.seniority_increments
    )
    assert ccnl.work_rules is not None
    assert longer.work_rules is not None
    assert longer.work_rules.leave_rules == ccnl.work_rules.leave_rules


def test_a_ccnl_without_leave_rules_scales_the_scatti() -> None:
    """No leave rules, nothing to scale in them."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    assert ccnl.work_rules is not None
    bare = ccnl.model_copy(
        update={"work_rules": ccnl.work_rules.model_copy(update={"leave_rules": None})}
    )
    longer = with_week_divisor(bare, WeeklyHours(Decimal(48)))
    assert longer.work_rules is not None
    assert longer.work_rules.leave_rules is None


def test_a_direct_proportion_needs_its_share() -> None:
    """The proportion follows the pay share, which must be stated."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    week = ccnl.work_rules.time_supplements.week_divisors[0].model_dump()
    with pytest.raises(ValidationError, match="needs the pay_share"):
        WeekDivisor.model_validate({**week, "pay_share": None})
