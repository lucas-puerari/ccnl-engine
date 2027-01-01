"""Boundaries of the monthly commission guarantee and its TFR share."""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal, localcontext

import pytest

from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.variable_pay.commission.guarantee.services import (
    COMMISSION_GUARANTEE,
    GUARANTEE_OF_ABSENCE,
    with_commission_guarantee,
)
from tests.mutation.italian_payroll_engine.variable_pay.commission.guarantee.test_guarantee import (  # noqa: E501
    _COMMERCIO,
    _MARCH,
    _paid,
)


def test_the_top_up_description_identifies_the_commission_minimum() -> None:
    """The allowance labels the shortfall as the minimum for commission staff."""
    paid = with_commission_guarantee(
        _COMMERCIO,
        "OV1",
        _MARCH,
        Decimal(1187),
        Decimal("58.35"),
        Decimal(1),
        regular=True,
    ).level_by_code("OV1")
    (top_up,) = [a for a in paid.fixed_allowances if a.code == COMMISSION_GUARANTEE]

    assert top_up.description == "minimum of the staff paid by commission"


def test_a_one_euro_shortfall_is_paid() -> None:
    """The minimum of 1246.35 less 1187 and 58.35 still leaves 1.00 due."""
    _, top_up = _paid(Decimal(1187), "58.35")

    assert top_up == Decimal("1.00")


@pytest.mark.parametrize(
    ("paid_absences", "suspensions", "code", "expected"),
    [
        # Cash: 2.005 - 1.00 rounds to 1.01; TFR: 2.005 - 1.01 rounds to 1.00.
        pytest.param("1.00", "1.01", GUARANTEE_OF_ABSENCE, "0.01", id="cash-only"),
        # Cash: 2.005 - 0.99 rounds to 1.02; TFR: 2.005 - 1.00 rounds to 1.01.
        pytest.param("0.99", "1.00", COMMISSION_GUARANTEE, "1.01", id="in-tfr"),
    ],
)
def test_a_half_cent_shortfall_rounds_up(
    paid_absences: str, suspensions: str, code: str, expected: str
) -> None:
    """Before absences, half of (1246.35 - 1187) less 27.67 leaves 2.005."""
    with localcontext() as context:
        context.rounding = ROUND_HALF_EVEN
        paid = with_commission_guarantee(
            _COMMERCIO,
            "OV1",
            _MARCH,
            Decimal(1187),
            Decimal("27.67"),
            Decimal("0.5"),
            regular=True,
            paid_absences=Decimal(paid_absences),
            suspensions=Decimal(suspensions),
        ).level_by_code("OV1")
    (top_up,) = [a for a in paid.fixed_allowances if a.code == code]

    assert top_up.monthly.value_at(_MARCH) == Decimal(expected)


def test_the_fixed_part_leaves_the_other_levels_unchanged() -> None:
    """The agreed fixed part replaces the table only for the selected level."""
    other_levels = tuple(level for level in _COMMERCIO.levels if level.code != "OV1")
    paid = with_commission_guarantee(
        _COMMERCIO, "OV1", _MARCH, Decimal(1000), Decimal(0), Decimal(1), regular=False
    )

    assert tuple(level for level in paid.levels if level.code != "OV1") == other_levels


def test_a_monthly_only_guarantee_does_not_set_an_annual_floor() -> None:
    """Commercio art. 221 has no annual floor role for extra months."""
    paid = with_commission_guarantee(
        _COMMERCIO, "OV1", _MARCH, Decimal(1000), Decimal(0), Decimal(1), regular=False
    )

    assert paid.work_rules == _COMMERCIO.work_rules


def test_a_ccnl_without_work_rules_is_unchanged() -> None:
    """With no work rules and no fixed part, there is no guarantee to apply."""
    bare = _COMMERCIO.model_copy(update={"work_rules": None})

    assert (
        with_commission_guarantee(
            bare, "OV1", _MARCH, None, Decimal(30), Decimal(1), regular=True
        )
        is bare
    )


def test_a_missing_fixed_part_is_reported_as_a_base_salary_error() -> None:
    """Unstated, a month with commissions stops: no silent table.

    The structured error identifies the calculation that needs the fixed part.
    """
    with pytest.raises(MissingRequiredFactError, match="fixed_part") as error:
        _paid(None, "30")

    assert error.value.feature == "base_salary"
