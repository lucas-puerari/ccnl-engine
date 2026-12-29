"""The hourly divisor of a level takes the place of the CCNL's."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.models import HourlyPay
from italian_payroll_engine.compensation.models import CCNLParameters
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.week.rules import with_level_divisor

_ANCE = load_ccnl("edilizia-ance")
_DAY = date(2026, 4, 1)
_GRAFICA = load_ccnl("grafica-editoria-aieg")


def test_a_level_with_a_divisor_swaps_it_in() -> None:
    """D1 sets 208: the CCNL of the run divides by 208."""
    ccnl = with_level_divisor(_ANCE, "D1")

    assert ccnl.parameters.hourly_divisor.value_at(_DAY) == Decimal(208)


@pytest.mark.parametrize("code", ["1", "unknown", None])
def test_other_levels_keep_the_ccnl_divisor(code: str | None) -> None:
    """No divisor of the level, or no such level: the CCNL unchanged."""
    assert with_level_divisor(_ANCE, code) is _ANCE


def test_the_holiday_hours_of_a_level() -> None:
    """9.6 hours for D1 and D2, 8 for the others and without a level."""
    spec = _ANCE.parameters.hourly_pay
    assert spec is not None

    assert spec.holiday_hours_of("D2") == Decimal("9.6")
    assert spec.holiday_hours_of("1") == Decimal(8)
    assert spec.holiday_hours_of(None) == Decimal(8)


def test_the_holiday_hours_of_a_week() -> None:
    """Building crafts: 10 on a week of 48 hours, 8 on another or none stated."""
    spec = load_ccnl("edilizia-artigianato-cna").parameters.hourly_pay
    assert spec is not None

    weeks = (Decimal(48), Decimal(40), None)
    assert [spec.holiday_hours_of("3", week) for week in weeks] == [10, 8, 8]


def test_the_hours_of_a_level_come_before_those_of_a_week() -> None:
    """The guard of ANCE keeps 9.6 whatever the week says."""
    spec = _ANCE.parameters.hourly_pay
    assert spec is not None
    both = spec.model_copy(update={"holiday_hours_by_week": {Decimal(48): Decimal(10)}})

    assert both.holiday_hours_of("D2", Decimal(48)) == Decimal("9.6")


@pytest.mark.parametrize(
    ("hours", "field", "own"),
    [
        (None, "holiday_hours_by_level", {"D1": Decimal("9.6")}),
        (Decimal(8), "holiday_hours_by_level", {"D1": Decimal(0)}),
        (None, "holiday_hours_by_week", {Decimal(48): Decimal(10)}),
        (Decimal(8), "holiday_hours_by_week", {Decimal(48): Decimal(0)}),
    ],
)
def test_hours_apart_need_hours_and_must_be_positive(
    hours: Decimal | None, field: str, own: dict[object, Decimal]
) -> None:
    """Hours of a level or week without those of the others, or of zero, fail."""
    spec = _ANCE.parameters.hourly_pay
    assert spec is not None
    data = spec.model_dump() | {
        "holiday_hours": hours,
        "holiday_hours_by_level": {},
        field: own,
    }
    if hours is None:
        data["holiday_provenance"] = None

    with pytest.raises(ValueError, match="holiday hours apart need positive hours"):
        HourlyPay.model_validate(data)


def test_a_category_with_a_divisor_swaps_it_in() -> None:
    """Grafica impiegati divide by 170, operai and the unstated by 173."""
    impiegato = with_level_divisor(_GRAFICA, "D2", WorkerCategory.IMPIEGATO)
    assert impiegato.parameters.hourly_divisor.value_at(_DAY) == Decimal(170)
    assert with_level_divisor(_GRAFICA, "D2", WorkerCategory.OPERAIO) is _GRAFICA
    assert with_level_divisor(_GRAFICA, "D2") is _GRAFICA


def test_a_category_divisor_must_be_positive() -> None:
    """A divisor of zero for a category fails like the CCNL's own."""
    data = _GRAFICA.parameters.model_dump()
    data["hourly_divisor_by_category"]["impiegato"]["periods"][0]["value"] = "0"
    with pytest.raises(ValueError, match="hourly_divisor_by_category"):
        CCNLParameters.model_validate(data)
