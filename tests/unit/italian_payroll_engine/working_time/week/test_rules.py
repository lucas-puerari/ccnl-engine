"""The hourly divisor of the normal week stated, swapped into the CCNL."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.working_time.models import TimeSupplements
from italian_payroll_engine.working_time.week.divisor.rules import WeekDivisor
from italian_payroll_engine.working_time.week.rules import (
    with_level_divisor,
    with_week_divisor,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_DAY = date(2026, 3, 10)


def _ccnl() -> CCNL:
    return load_ccnl("commercio-confcommercio")


def test_the_week_of_45_hours_divides_by_195() -> None:
    """Every period with a divisor reads 195; the week becomes 45."""
    ccnl = with_week_divisor(_ccnl(), WeeklyHours(Decimal(45)))
    periods = ccnl.parameters.hourly_divisor.periods

    assert {p.value for p in periods if p.value is not None} == {Decimal(195)}
    assert ccnl.parameters.hourly_divisor.value_at(_DAY) == Decimal(195)
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    assert supplements.hourly_divisor_weekly_hours == 45
    period = ccnl.parameters.hourly_divisor.period_at(_DAY)
    assert period is not None
    assert period.provenance is not None
    assert period.provenance.location is not None
    assert "45 ore" in (period.provenance.location.quote or "")


def test_the_occhiali_six_by_six_week_divides_by_156() -> None:
    """Art. 54 of the 2026 renewal: 173 for 40 hours, 156 for the 6x6."""
    ccnl = with_week_divisor(
        load_ccnl("occhiali-occhialeria-industria"), WeeklyHours(Decimal(36))
    )

    assert ccnl.parameters.hourly_divisor.value_at(_DAY) == Decimal(156)


@pytest.mark.parametrize(
    ("level", "hours", "divisor"),
    [
        ("E", None, "164.58"),
        ("E", Decimal(36), "156"),
        ("B", None, "156"),
        ("B", Decimal(38), "164.58"),
        (None, None, "156"),
    ],
)
def test_the_week_of_the_level_holds_when_none_is_stated(
    level: str | None, hours: Decimal | None, divisor: str
) -> None:
    """AIOP-ARIS arts. 18 and 58: 38 hours for E, 26 x 6.33; 36 for B."""
    ccnl = with_week_divisor(
        load_ccnl("sanita-privata-aiop-aris"),
        None if hours is None else WeeklyHours(hours),
        level_code=level,
    )

    assert ccnl.parameters.hourly_divisor.value_at(_DAY) == Decimal(divisor)


@pytest.mark.parametrize("hours", [None, Decimal(40), Decimal(37)])
def test_a_week_without_a_divisor_of_its_own_keeps_the_ccnl(
    hours: Decimal | None,
) -> None:
    """Not stated, the CCNL week, or a week the CCNL sets no divisor for."""
    ccnl = _ccnl()
    week = None if hours is None else WeeklyHours(hours)
    assert with_week_divisor(ccnl, week) is ccnl


def test_a_ccnl_without_week_divisors_is_unchanged() -> None:
    """Chimica sets one divisor whatever the week."""
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    assert with_week_divisor(ccnl, WeeklyHours(Decimal(42))) is ccnl


def test_a_ccnl_without_work_rules_is_unchanged() -> None:
    """No time supplements: nothing to swap."""
    ccnl = _ccnl().model_copy(update={"work_rules": None})
    assert with_week_divisor(ccnl, WeeklyHours(Decimal(45))) is ccnl


def test_work_rules_without_time_supplements_are_unchanged() -> None:
    """Work rules that set no time supplements: nothing to swap."""
    ccnl = _ccnl()
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.model_copy(update={"time_supplements": None})
    bare = ccnl.model_copy(update={"work_rules": rules})
    assert with_week_divisor(bare, WeeklyHours(Decimal(45))) is bare


def test_a_gap_in_the_divisor_stays_a_gap() -> None:
    """A period without a divisor does not take the one of the week."""
    ccnl = _ccnl()
    series = ccnl.parameters.hourly_divisor
    gap = series.periods[0].model_copy(update={"value": None})
    params = ccnl.parameters.model_copy(
        update={"hourly_divisor": series.model_copy(update={"periods": (gap,)})}
    )
    swapped = with_week_divisor(
        ccnl.model_copy(update={"parameters": params}), WeeklyHours(Decimal(45))
    )
    assert swapped.parameters.hourly_divisor.periods[0].value is None


def _divisor(week: int) -> WeekDivisor:
    rules = _ccnl().work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    provenance = rules.time_supplements.week_divisors[0].provenance
    return WeekDivisor(
        weekly_hours=Decimal(week), divisor=Decimal(182), provenance=provenance
    )


@pytest.mark.parametrize(
    ("own", "weeks"),
    [(40, (40,)), (40, (42, 42)), (None, (42, 42))],
)
def test_week_divisors_name_distinct_weeks(
    own: int | None, weeks: tuple[int, ...]
) -> None:
    """The CCNL week again, or one week twice: rejected."""
    with pytest.raises(ValidationError, match="week_divisors"):
        TimeSupplements(
            hourly_divisor_weekly_hours=None if own is None else Decimal(own),
            week_divisors=tuple(_divisor(w) for w in weeks),
        )


def test_distinct_week_divisors_are_accepted() -> None:
    """40 for the CCNL divisor, 42 and 45 apart."""
    supplements = TimeSupplements(
        hourly_divisor_weekly_hours=Decimal(40),
        week_divisors=(_divisor(42), _divisor(45)),
    )
    assert [w.weekly_hours for w in supplements.week_divisors] == [42, 45]


def test_week_divisors_without_the_ccnl_week_are_accepted() -> None:
    """A divisor for every week but 42: no week of the CCNL divisor."""
    supplements = TimeSupplements(week_divisors=(_divisor(42),))
    assert supplements.hourly_divisor_weekly_hours is None


def _level(ccnl: CCNL, code: str) -> tuple[Decimal, dict[str, Decimal]]:
    (level,) = (lv for lv in ccnl.levels if lv.code == code)
    return level.base_salary.value_at(_DAY), {
        a.code: a.monthly.value_at(_DAY) for a in level.fixed_allowances
    }


def test_a_pay_share_scales_the_hourly_base_of_every_level() -> None:
    """Laterizi at 50 hours: minimo and contingenza x 1.25, EDR kept.

    The cycle maggiorazione of art. 68 is a percentage allowance, zero as
    an amount.
    """
    ccnl = load_ccnl("laterizi-industria-f021")
    longer = with_week_divisor(ccnl, WeeklyHours(Decimal(50)))

    assert longer.parameters.hourly_divisor.value_at(_DAY) == Decimal("217.5")
    assert _level(longer, "D") == (
        Decimal("1723.90"),
        {
            "CONTINGENZA": Decimal("644.99"),
            "EDR": Decimal("10.33"),
            "LONG_WEEK_RATE": Decimal(0),
        },
    )
    assert _level(longer, "A")[0] == Decimal("2525.48")
    assert _level(ccnl, "D")[0] == Decimal("1379.12")


def test_a_week_without_a_pay_share_keeps_the_levels() -> None:
    """Commercio at 45 hours: divisor 195, the same levels."""
    ccnl = _ccnl()
    work = ccnl.work_rules
    assert work is not None
    supplements = work.time_supplements
    assert supplements is not None
    base = supplements.overtime_bands[0]
    alternative = base.model_copy(update={"code": "long_week_test"})
    own = supplements.model_copy(update={"long_week_overtime_bands": (alternative,)})
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"time_supplements": own})}
    )
    found = with_week_divisor(ccnl, WeeklyHours(Decimal(45)))
    assert found.levels == ccnl.levels
    assert found.work_rules is not None
    assert found.work_rules.time_supplements is not None
    assert (
        found.work_rules.time_supplements.overtime_bands == supplements.overtime_bands
    )


@pytest.mark.parametrize("has_leave", [False, True])
def test_direct_proportion_reaches_permits(has_leave: bool) -> None:
    """The 48-hour week takes 207.6 and multiplies 104 and 124 hours by 1.2."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    rules = ccnl.work_rules
    assert rules is not None
    if not has_leave:
        ccnl = ccnl.model_copy(
            update={"work_rules": rules.model_copy(update={"leave_rules": None})}
        )
    found = with_week_divisor(ccnl, WeeklyHours(Decimal(48)))
    assert found.parameters.hourly_divisor.value_at(_DAY) == Decimal("207.6")
    assert found.work_rules is not None
    leave = found.work_rules.leave_rules
    if has_leave:
        assert leave is not None
        (permit,) = leave.permits
        assert [rule.hours for rule in permit.annual_hours] == [
            Decimal("124.8"),
            Decimal("148.8"),
        ]
    else:
        assert leave is None


@pytest.mark.parametrize(
    ("stated", "expected"), [(None, 170), (WorkerCategory.OPERAIO, 173)]
)
def test_level_category_is_a_divisor_fallback(
    stated: WorkerCategory | None, expected: int
) -> None:
    """The inferred category gives 170 unless the worker states another category."""
    ccnl = load_ccnl("grafica-editoria-aieg")
    level = ccnl.level_by_code("D2").model_copy(
        update={"category": WorkerCategory.IMPIEGATO}
    )
    found = with_level_divisor(
        ccnl.model_copy(update={"levels": (level,)}), "D2", stated
    )
    assert found.parameters.hourly_divisor.value_at(_DAY) == Decimal(expected)


@pytest.mark.parametrize("share", [Decimal(1), Decimal("2.01")])
def test_a_pay_share_is_above_one_and_at_most_two(share: Decimal) -> None:
    """A share of the pay of a longer week: (1, 2]."""
    rules = load_ccnl("laterizi-industria-f021").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    week = rules.time_supplements.week_divisors[-1]
    with pytest.raises(ValidationError):
        WeekDivisor.model_validate({**week.model_dump(), "pay_share": share})
