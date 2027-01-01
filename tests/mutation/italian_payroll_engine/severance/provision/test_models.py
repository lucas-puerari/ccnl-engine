"""TFR fund at 31 December and quotas of a year: validated on construction."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import TfrAdvancePaid, TfrFundBalance, TfrQuotaYtd
from italian_payroll_engine.severance.provision.models import checked_quotas
from tests.mutation.italian_payroll_engine.refusals import assert_refused


def test_valid_balance_keeps_its_values() -> None:
    """A balance in cents at 31 December of a year is accepted."""
    balance = TfrFundBalance(2025, Decimal("12345.67"))
    assert (balance.year, balance.amount) == (2025, Decimal("12345.67"))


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


def test_quotas_of_a_year_add_up_signed() -> None:
    """An adjustment run that lowers the TFR base posts a negative quota."""
    quotas = TfrQuotaYtd(2026).plus(Decimal("163.03")).plus(Decimal("-3.03"))
    assert quotas == TfrQuotaYtd(2026, Decimal("160.00"))


@pytest.mark.parametrize(
    ("year", "amount", "field"),
    [
        (1969, Decimal(0), "TfrQuotaYtd.year"),
        (2026, Decimal("1.001"), "TfrQuotaYtd.amount"),
        (2026, 1, "TfrQuotaYtd.amount"),
    ],
)
def test_invalid_quotas_are_rejected(year: object, amount: object, field: str) -> None:
    """An early year, a sub-cent or non-Decimal amount."""
    with pytest.raises(InvalidInputError) as raised:
        TfrQuotaYtd(year, amount)  # type: ignore[arg-type]
    assert raised.value.field == field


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
