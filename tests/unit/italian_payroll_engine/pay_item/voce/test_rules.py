"""The payslip voce of a pay item: code, unit, quantity, rate and column."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.pay_item.facade import (
    AbsenceDeduction,
    BonusEarning,
    CompetencePeriod,
    FixedAllowanceEarning,
    OvertimeEarning,
)
from italian_payroll_engine.pay_item.models import (
    BaseSalaryEarning,
    EmployeeWithholdingItem,
    EmployerContributionItem,
    ExtraMonthEarning,
    NightHolidayShiftEarning,
    PayItem,
    TaxCreditItem,
)
from italian_payroll_engine.pay_item.voce.rules import (
    VoceSide,
    VoceUnit,
    measure,
    side,
    unit,
    unit_rate,
    voce_code,
)

_COMMON: dict[str, Any] = {
    "item_id": "x",
    "competence_period": CompetencePeriod(year=2026, month=3),
    "payment_date": date(2026, 3, 27),
}


@pytest.mark.parametrize(
    ("item", "code", "unit", "quantity", "rate", "side"),
    [
        (
            BaseSalaryEarning(
                **_COMMON, quantity=Decimal(1), amount=Decimal("1257.46")
            ),
            "base_salary_earning",
            VoceUnit.UNITS,
            Decimal(1),
            Decimal("1257.46000"),
            VoceSide.EARNING,
        ),
        (
            FixedAllowanceEarning(
                **_COMMON,
                quantity=Decimal(1),
                amount=Decimal("524.22"),
                allowance_code="CONTINGENZA_EDR",
            ),
            "fixed_allowance_earning:CONTINGENZA_EDR",
            VoceUnit.UNITS,
            Decimal(1),
            Decimal("524.22000"),
            VoceSide.EARNING,
        ),
        (
            ExtraMonthEarning(
                **_COMMON, quantity=Decimal(1), amount=Decimal(100), month_number=13
            ),
            "extra_month_earning:13",
            VoceUnit.UNITS,
            Decimal(1),
            Decimal("100.00000"),
            VoceSide.EARNING,
        ),
        (
            OvertimeEarning(
                **_COMMON,
                quantity=Decimal(4),
                amount=Decimal("62.50"),
                hours=Decimal(4),
            ),
            "overtime_earning",
            VoceUnit.HOURS,
            Decimal(4),
            Decimal("15.62500"),
            VoceSide.EARNING,
        ),
        (
            NightHolidayShiftEarning(
                **_COMMON, quantity=Decimal(1), amount=Decimal(30)
            ),
            "night_holiday_shift_earning",
            VoceUnit.UNITS,
            Decimal(1),
            Decimal("30.00000"),
            VoceSide.EARNING,
        ),
        (
            AbsenceDeduction(
                **_COMMON,
                quantity=Decimal(16),
                amount=Decimal(-150),
                absence_days=Decimal(2),
            ),
            "absence_deduction",
            VoceUnit.DAYS,
            Decimal(2),
            Decimal("-75.00000"),
            VoceSide.DEDUCTION,
        ),
        (
            EmployeeWithholdingItem(**_COMMON, quantity=Decimal(0), amount=Decimal(9)),
            "employee_withholding_item",
            VoceUnit.UNITS,
            Decimal(0),
            None,
            VoceSide.DEDUCTION,
        ),
        (
            EmployerContributionItem(**_COMMON, quantity=Decimal(1), amount=Decimal(7)),
            "employer_contribution_item",
            VoceUnit.UNITS,
            Decimal(1),
            Decimal("7.00000"),
            VoceSide.EMPLOYER,
        ),
        (
            TaxCreditItem(**_COMMON, quantity=Decimal(1), amount=Decimal(80)),
            "tax_credit_item",
            VoceUnit.UNITS,
            Decimal(1),
            Decimal("80.00000"),
            VoceSide.FIGURATIVE,
        ),
    ],
)
def test_the_voce_of_an_item(
    item: PayItem,
    code: str,
    unit: VoceUnit,
    quantity: Decimal,
    rate: Decimal | None,
    side: VoceSide,
) -> None:
    """Code with its qualifier, the unit it is counted in, rate and column."""
    assert (item.voce_code, item.unit, item.voce_quantity, item.rate, item.side) == (
        code,
        unit,
        quantity,
        rate,
        side,
    )


_PERIOD = CompetencePeriod(year=2026, month=7)
_PAID = date(2026, 7, 31)


def _overtime(hours: Decimal, quantity: Decimal, amount: Decimal) -> OvertimeEarning:
    return OvertimeEarning(
        item_id="o1",
        competence_period=_PERIOD,
        payment_date=_PAID,
        quantity=quantity,
        amount=amount,
        hours=hours,
    )


def test_hours_are_the_unit_and_their_measure() -> None:
    """Four hours of overtime count in hours, 4, not in the quantity of 3."""
    item = _overtime(Decimal(4), Decimal(3), Decimal(100))

    assert unit(item) is VoceUnit.HOURS
    assert measure(item) == Decimal(4)


def test_half_an_hour_is_still_hours() -> None:
    """Hours above zero count, so 0.5 is a measure of hours."""
    item = _overtime(Decimal("0.5"), Decimal(3), Decimal(100))

    assert unit(item) is VoceUnit.HOURS
    assert measure(item) == Decimal("0.5")


def test_zero_hours_do_not_count() -> None:
    """Zero hours are no hours: the line counts its quantity in units."""
    item = _overtime(Decimal(0), Decimal(3), Decimal(100))

    assert unit(item) is VoceUnit.UNITS
    assert measure(item) == Decimal(3)


def test_days_are_the_unit_of_an_absence_and_not_its_quantity() -> None:
    """Two absence days count in days, 2, not the quantity of 5."""
    item = AbsenceDeduction(
        item_id="a1",
        competence_period=_PERIOD,
        payment_date=_PAID,
        quantity=Decimal(5),
        amount=Decimal(100),
        absence_days=Decimal(2),
    )

    assert unit(item) is VoceUnit.DAYS
    assert measure(item) == Decimal(2)


def test_a_line_with_neither_hours_nor_days_counts_its_quantity() -> None:
    """A bonus of quantity 3 counts in units and measures 3."""
    item = BonusEarning(
        item_id="b1",
        competence_period=_PERIOD,
        payment_date=_PAID,
        quantity=Decimal(3),
        amount=Decimal(100),
    )

    assert unit(item) is VoceUnit.UNITS
    assert measure(item) == Decimal(3)


def test_the_unit_rate_is_the_amount_over_the_measure_half_up() -> None:
    """One euro over 64 hours is 0.015625, which rounds half up to 0.01563."""
    item = _overtime(Decimal(64), Decimal(64), Decimal(1))

    assert unit_rate(item) == Decimal("0.01563")


def test_a_zero_quantity_has_no_unit_rate() -> None:
    """With nothing to measure there is no rate."""
    item = _overtime(Decimal(0), Decimal(0), Decimal(100))

    assert unit_rate(item) is None


def test_a_fixed_allowance_without_a_code_has_no_qualifier() -> None:
    """An empty allowance code adds no ':' qualifier to the voce code."""
    item = FixedAllowanceEarning(
        item_id="f1",
        competence_period=_PERIOD,
        payment_date=_PAID,
        quantity=Decimal(1),
        amount=Decimal(50),
    )

    assert voce_code(item) == "fixed_allowance_earning"


def test_an_absence_is_a_deduction_and_overtime_an_earning() -> None:
    """The column follows the kind; a kind not listed is an earning."""
    absence = AbsenceDeduction(
        item_id="a1",
        competence_period=_PERIOD,
        payment_date=_PAID,
        quantity=Decimal(1),
        amount=Decimal(100),
        absence_days=Decimal(1),
    )

    assert side(absence) is VoceSide.DEDUCTION
    assert side(_overtime(Decimal(4), Decimal(4), Decimal(100))) is VoceSide.EARNING
