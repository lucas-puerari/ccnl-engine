"""The ratei of an extra month imported from another payroll, validated."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.balance.inputs import ImportedRatei
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from tests.unit.italian_payroll_engine.refusals import assert_refused

_FIELDS: dict[str, object] = {
    "kind": "fourteenth",
    "payment_year": 2026,
    "through": date(2026, 3, 31),
    "matured": Decimal(9),
}


def _ratei(**changes: object) -> ImportedRatei:
    return ImportedRatei(**{**_FIELDS, **changes})  # type: ignore[arg-type]


def test_the_kind_is_a_member_or_its_value() -> None:
    """``"fourteenth"`` reads as the member; the member stays."""
    assert _ratei().kind is ExtraMonthKind.FOURTEENTH
    assert _ratei(kind=ExtraMonthKind.THIRTEENTH).kind is ExtraMonthKind.THIRTEENTH


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("kind", "fifteenth"),
        ("kind", 14),
        ("payment_year", True),
        ("payment_year", 1899),
        ("payment_year", 3000),
        ("through", "2026-03-31"),
        ("through", date(2024, 12, 31)),
        ("through", date(2027, 1, 1)),
        ("matured", Decimal(-1)),
        ("matured", Decimal(13)),
        ("matured", 9),
        ("liquidated", Decimal(10)),
        ("liquidated", Decimal(-1)),
        ("weighted", Decimal(10)),
        ("weighted", Decimal(-1)),
        ("insurer_ratei", Decimal(-1)),
        ("insurer_ratei", 63),
    ],
)
def test_each_field_is_checked_by_name(field: str, value: object) -> None:
    """The error names the field it is about."""
    with pytest.raises(InvalidInputError) as raised:
        _ratei(**{field: value})
    assert raised.value.field == f"ImportedRatei.{field}"
    assert raised.value.feature == "opening_balances"
    if field == "kind" and value == "fifteenth":
        assert str(raised.value) == (
            "ImportedRatei.kind must be one of ['thirteenth', 'fourteenth']; "
            "got 'fifteenth'"
        )
    if field == "through" and value == date(2024, 12, 31):
        assert str(raised.value) == (
            "through must fall in 2025 or 2026, the window of the payment; "
            "got 2024-12-31"
        )


def test_the_bounds_are_valid() -> None:
    """Twelve all paid and weighing twelve; none; the year before."""
    full = _ratei(matured=Decimal(12), liquidated=Decimal(12), weighted=Decimal(12))
    assert full.liquidated == full.weighted == Decimal(12)
    assert _ratei(matured=Decimal(0)).weighted is None
    assert _ratei(matured=Decimal(0), weighted=Decimal(0)).weighted == Decimal(0)
    assert _ratei(through=date(2025, 1, 1), payment_year=2026).through.year == 2025
    assert _ratei(payment_year=1900, through=date(1900, 1, 1)).payment_year == 1900
    assert _ratei(payment_year=2999, through=date(2999, 1, 1)).payment_year == 2999


def test_the_engine_records_a_window_whose_days_it_does_not_know() -> None:
    """Every field carried, the days left to the engine."""
    window = _ratei(liquidated=Decimal(2), weighted=Decimal(4)).window()
    assert (window.kind, window.payment_year, window.through) == (
        ExtraMonthKind.FOURTEENTH,
        2026,
        date(2026, 3, 31),
    )
    assert (window.matured, window.liquidated, window.weighted) == (
        Decimal(9),
        Decimal(2),
        Decimal(4),
    )
    # Two of nine matured ratei paid, at a total weight of four.
    assert window.liquidated_weighted == Decimal(8) / Decimal(9)
    assert not window.days_known
    assert window.non_accruing_days == window.unknown_days == ()


def test_the_insurer_part_is_unknown_until_stated() -> None:
    """Zero is a statement: no insurer paid any of the ratei."""
    assert _ratei().window().insurer_ratei is None
    assert _ratei(insurer_ratei=Decimal(0)).window().insurer_ratei == Decimal(0)
    assert _ratei(insurer_ratei=Decimal(64)).window().insurer_ratei == Decimal(64)


def test_matured_ratei_at_no_hours_say_what_to_state() -> None:
    """A rateo matures at hours above zero; unknown hours are ``None``."""
    assert_refused(
        lambda: _ratei(weighted=Decimal(0)),
        "weighted is 0 for 9 matured ratei: a rateo matures at hours above zero; "
        "state their weight or None for unknown",
        "ImportedRatei.weighted",
        "opening_balances",
    )
