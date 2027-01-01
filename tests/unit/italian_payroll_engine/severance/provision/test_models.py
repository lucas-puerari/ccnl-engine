"""TFR fund at 31 December and quotas of a year: validated on construction."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_UP, Decimal, localcontext
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import TfrAdvancePaid, TfrFundBalance, TfrQuotaYtd
from italian_payroll_engine.severance.provision.models import (
    checked_quotas,
    quotas_with,
)
from tests.unit.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable


def test_valid_balance_keeps_its_values() -> None:
    """A balance in cents at 31 December of a year is accepted."""
    balance = TfrFundBalance(2025, Decimal("12345.67"))
    assert (balance.year, balance.amount) == (2025, Decimal("12345.67"))
    boundary = TfrFundBalance(1900, Decimal(50), Decimal(50), Decimal(20), Decimal(20))
    assert boundary.revaluations == Decimal(50)
    assert boundary.advances_taxable == Decimal(20)


@pytest.mark.parametrize(
    ("year", "amount", "field"),
    [
        ("2025", Decimal(0), "TfrFundBalance.year"),
        (1899, Decimal(0), "TfrFundBalance.year"),
        (2025, Decimal("-0.01"), "TfrFundBalance.amount"),
        (2025, Decimal("1.005"), "TfrFundBalance.amount"),
        (2025, 100, "TfrFundBalance.amount"),
    ],
)
def test_invalid_balance_is_rejected(year: object, amount: object, field: str) -> None:
    """A non-int or early year, a negative, sub-cent or non-Decimal amount."""
    with pytest.raises(InvalidInputError) as raised:
        TfrFundBalance(year, amount)  # type: ignore[arg-type]
    assert raised.value.field == field
    assert raised.value.feature == "employment_facts"


def test_subcent_balance_is_rejected_under_round_up_context() -> None:
    """The cents rule does not depend on the caller's rounding mode."""
    with localcontext() as context:
        context.prec = 3
        context.rounding = ROUND_UP
        # Half-up quantization of 9.991 is 9.99, but round-up would overflow.
        with pytest.raises(InvalidInputError) as raised:
            TfrFundBalance(2025, Decimal("9.991"))
    assert raised.value.field == "TfrFundBalance.amount"


def test_a_balance_states_its_revaluations_and_advances() -> None:
    """The revaluations it holds and the advances paid out of it."""
    balance = TfrFundBalance(2025, Decimal("100.00"), Decimal("4.50"), Decimal(0))
    assert (balance.revaluations, balance.advances) == (Decimal("4.50"), Decimal(0))


@pytest.mark.parametrize(
    ("revaluations", "advances", "field"),
    [
        (Decimal("100.01"), None, "TfrFundBalance.revaluations"),
        (Decimal("-1.00"), None, "TfrFundBalance.revaluations"),
        (None, Decimal("0.001"), "TfrFundBalance.advances"),
    ],
)
def test_invalid_revaluations_or_advances_are_rejected(
    revaluations: Decimal | None, advances: Decimal | None, field: str
) -> None:
    """Revaluations above the fund, a negative or a sub-cent amount."""
    with pytest.raises(InvalidInputError) as raised:
        TfrFundBalance(2025, Decimal("100.00"), revaluations, advances)
    assert raised.value.field == field
    assert raised.value.feature == "employment_facts"


def test_quotas_of_a_year_add_up_signed() -> None:
    """An adjustment run that lowers the TFR base posts a negative quota."""
    assert TfrQuotaYtd(1970, Decimal("-0.01")).amount == Decimal("-0.01")
    quotas = TfrQuotaYtd(2026).plus(Decimal("163.03")).plus(Decimal("-3.03"))
    assert quotas == TfrQuotaYtd(2026, Decimal("160.00"))


@pytest.mark.parametrize(
    ("year", "amount", "field"),
    [
        (1969, Decimal(0), "TfrQuotaYtd.year"),
        (10000, Decimal(0), "TfrQuotaYtd.year"),
        (2026, Decimal("1.001"), "TfrQuotaYtd.amount"),
        (2026, 1, "TfrQuotaYtd.amount"),
    ],
)
def test_invalid_quotas_are_rejected(year: object, amount: object, field: str) -> None:
    """An early year, a sub-cent or non-Decimal amount."""
    with pytest.raises(InvalidInputError) as raised:
        TfrQuotaYtd(year, amount)  # type: ignore[arg-type]
    assert raised.value.field == field
    assert raised.value.feature == "employment_facts"


def test_the_advances_of_a_year_add_up_apart_from_its_quotas() -> None:
    """An advance does not lower the quotas; a run without one adds none."""
    quota = TfrQuotaYtd(2026, Decimal("92.83"))
    first = TfrAdvancePaid(date(2026, 1, 20), Decimal(700))
    second = TfrAdvancePaid(date(2026, 3, 1), Decimal(50))
    assert quota.advances == ()
    paid = quota.plus(Decimal("92.83"), (second,)).plus(Decimal(0), (first,))
    assert paid.plus(Decimal(1)) == TfrQuotaYtd(
        2026, Decimal("186.66"), (first, second)
    )
    assert paid.advances == (first, second)


@pytest.mark.parametrize(
    "advances",
    [
        Decimal(1),
        None,
        (Decimal(1),),
        (TfrAdvancePaid(date(2025, 12, 31), Decimal(1)),),
    ],
)
def test_invalid_advances_of_a_year_are_rejected(advances: object) -> None:
    """No tuple of advances, or one of another year."""
    with pytest.raises(InvalidInputError) as raised:
        TfrQuotaYtd(2026, Decimal(0), advances)  # type: ignore[arg-type]
    assert raised.value.field is not None
    assert raised.value.field.startswith("TfrQuotaYtd.advances")
    assert raised.value.feature == "employment_facts"


@pytest.mark.parametrize(
    ("day", "amount", "field"),
    [
        ("2026-01-20", Decimal(1), "TfrAdvancePaid.paid_on"),
        (date(2026, 1, 20), Decimal(0), "TfrAdvancePaid.amount"),
        (date(2026, 1, 20), Decimal("0.001"), "TfrAdvancePaid.amount"),
        (date(2026, 1, 20), 1, "TfrAdvancePaid.amount"),
    ],
)
def test_an_invalid_advance_paid_is_rejected(
    day: object, amount: object, field: str
) -> None:
    """No date, or an amount not above zero in cents."""
    with pytest.raises(InvalidInputError) as raised:
        TfrAdvancePaid(day, amount)  # type: ignore[arg-type]
    assert raised.value.field == field
    assert raised.value.feature == "employment_facts"


@pytest.mark.parametrize("name", ["taxable", "tax"])
@pytest.mark.parametrize("value", [Decimal(-1), Decimal("0.001"), 1, Decimal("50.01")])
def test_the_tax_of_an_advance_is_within_it(name: str, value: object) -> None:
    """Below zero, below the cent, no Decimal or above the 50 paid."""
    day = date(2026, 1, 20)
    with pytest.raises(InvalidInputError) as raised:
        TfrAdvancePaid(day, Decimal(50), **{name: value})  # type: ignore[arg-type]
    assert raised.value.field == f"TfrAdvancePaid.{name}"
    assert raised.value.feature == "employment_facts"
    whole = TfrAdvancePaid(day, Decimal(50), Decimal(50), Decimal(50))
    assert (whole.taxable, whole.tax) == (Decimal(50), Decimal(50))


def test_quotas_out_of_year_order_list_their_years() -> None:
    """One quota a year, the earlier first."""
    quotas = (TfrQuotaYtd(2026, Decimal(1)), TfrQuotaYtd(2025, Decimal(1)))

    assert_refused(
        partial(checked_quotas, quotas, "State.tfr_quotas", None),
        "tfr_quotas must hold one quota per year, in year order; got [2026, 2025]",
        "State.tfr_quotas",
        "employment_facts",
    )


@pytest.mark.parametrize(
    ("value", "field"),
    [
        (None, "State.tfr_quotas"),
        ((1,), "State.tfr_quotas[0]"),
    ],
)
def test_checked_quotas_rejects_invalid_collection(value: object, field: str) -> None:
    """The collection and each item carry their field and feature."""
    with pytest.raises(InvalidInputError) as raised:
        checked_quotas(value, "State.tfr_quotas", None)
    assert raised.value.field == field
    assert raised.value.feature == "employment_facts"


@pytest.mark.parametrize("year", [1969, 10000, "2020"])
def test_checked_quotas_rejects_invalid_known_from(year: object) -> None:
    """The first fully known year is an integer from 1970 through 9999."""
    with pytest.raises(InvalidInputError) as raised:
        checked_quotas((), "State.tfr_quotas", year)
    assert raised.value.field == "State.tfr_quotas_known_from"
    assert raised.value.feature == "employment_facts"


@pytest.mark.parametrize("year", [1970, 9999])
def test_checked_quotas_accepts_boundary_known_from(year: int) -> None:
    """Both endpoints are included."""
    assert checked_quotas((), "State.tfr_quotas", year) == ()


def test_quotas_with_retains_new_advances() -> None:
    """A run adds its advances as well as its quota to the existing year."""
    advance = TfrAdvancePaid(date(2026, 2, 1), Decimal(5))
    assert quotas_with(
        (TfrQuotaYtd(2026, Decimal(10)),), 2026, Decimal(2), (advance,)
    ) == (TfrQuotaYtd(2026, Decimal(12), (advance,)),)


@pytest.mark.parametrize(
    ("construct", "field", "expected", "value"),
    [
        (
            lambda: TfrFundBalance(2025, Decimal("1.001")),
            "TfrFundBalance.amount",
            "an amount with at most two decimals",
            "Decimal('1.001')",
        ),
        (
            lambda: TfrFundBalance(2025, Decimal(1), revaluations=Decimal(2)),
            "TfrFundBalance.revaluations",
            "an amount within the fund (1)",
            "Decimal('2')",
        ),
        (
            lambda: TfrFundBalance(
                2025, Decimal(1), advances=Decimal(1), advances_taxable=Decimal(2)
            ),
            "TfrFundBalance.advances_taxable",
            "an amount within the advances (1)",
            "Decimal('2')",
        ),
        (
            lambda: TfrAdvancePaid(date(2025, 1, 1), Decimal(1), taxable=Decimal(2)),
            "TfrAdvancePaid.taxable",
            "an amount within the advance (1)",
            "Decimal('2')",
        ),
        (
            lambda: TfrQuotaYtd(
                2025, advances=(TfrAdvancePaid(date(2024, 1, 1), Decimal(1)),)
            ),
            "TfrQuotaYtd.advances",
            "advances paid in 2025",
            "TfrAdvancePaid(",
        ),
    ],
)
def test_refusals_describe_the_invalid_value(
    construct: Callable[[], object], field: str, expected: str, value: str
) -> None:
    """Refusals identify the constraint, offending value, field and feature."""
    with pytest.raises(InvalidInputError) as raised:
        construct()
    assert raised.value.field == field
    assert raised.value.feature == "employment_facts"
    assert f"must be {expected}; got {value}" in str(raised.value)
