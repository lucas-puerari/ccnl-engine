"""The elements a contractual-minimum fund base adds to the minimum."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.pension_fund.decision.rules import (
    minimum_extra,
    minimum_left_out,
    paid_named,
)


def _allowance(code: str, *, individual: bool = False) -> Allowance:
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2025, 1, 1), valid_until=None, value=Decimal(1)
            ),
        )
    )
    return Allowance(code=code, description=code, monthly=series, individual=individual)


_CHAIN = MonthlyPayChain(
    base=Decimal(1000),
    seniority=Decimal(40),
    allowances=(
        (_allowance("EPA"), Decimal(30)),
        (_allowance("EDR_2021"), Decimal(9)),
        (_allowance("superminimo", individual=True), Decimal(100)),
    ),
)
_PRIAMO = load_ccnl("logistica-trasporto-confetra").parameters.employer_funds[0]


@pytest.mark.parametrize(
    ("update", "extra"),
    [
        ({}, "170"),
        ({"minimum_individual": False}, "70"),
        ({"minimum_seniority": False}, "130"),
        ({"minimum_allowances": ()}, "140"),
        (
            {
                "minimum_allowances": (),
                "minimum_individual": False,
                "minimum_seniority": False,
            },
            "0",
        ),
    ],
    ids=["priamo", "no-individual", "no-seniority", "no-allowances", "none"],
)
def test_each_flag_adds_its_elements(update: dict[str, object], extra: str) -> None:
    """Priamo: EPA 30 + scatti 40 + superminimo 100; the EDR never counts."""
    fund = _PRIAMO.model_copy(update=update)

    assert minimum_extra(_CHAIN, fund) == Decimal(extra)


def _from(value: int, changed: int) -> TimeSeries:
    first, second = date(2025, 1, 1), date(2026, 1, 1)
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=first, valid_until=second, value=Decimal(value)),
            ValidityPeriod(valid_from=second, valid_until=None, value=Decimal(changed)),
        )
    )


@pytest.mark.parametrize(
    ("day", "named", "left_out"),
    [
        (date(2026, 3, 1), "5", "125"),
        (date(2025, 3, 1), "5", "50"),
        (date(2026, 3, 1), "other", "0"),
    ],
    ids=["in-force", "earlier", "unnamed-level"],
)
def test_the_share_of_the_level_is_left_out_of_the_pay_of_the_run(
    day: date, named: str, left_out: str
) -> None:
    """250 of 2,000, or 100 of 2,000 before, on the 1,000 a part-time run pays."""
    level = load_ccnl("metalmeccanico-confapi").levels[0]
    level = level.model_copy(update={"code": "5", "base_salary": _from(2000, 2000)})
    fund = _PRIAMO.model_copy(update={"minimum_leaves_out": {named: _from(100, 250)}})

    assert minimum_left_out(_CHAIN, fund, level, day) == Decimal(left_out)


@pytest.mark.parametrize(
    ("tfr_pay", "lost", "arrears", "left"),
    [
        ("1100", "0", "0", "1000"),
        ("1100", "275", "0", "750"),
        ("1100", "1100", "100", "100"),
        ("1100", "1200", "0", "0"),
        ("1100", "0", "-90", "910"),
        ("0", "0", "0", "0"),
        ("1", "0", "0", "1000"),
    ],
    ids=["whole", "quarter", "arrears", "beyond", "recovered", "no-pay", "one-euro"],
)
def test_the_named_pay_loses_the_share_the_absences_take(
    tfr_pay: str, lost: str, arrears: str, left: str
) -> None:
    """EUR 1,000 named of 1,100: a quarter lost leaves 750; arrears come whole."""
    assert paid_named(
        Decimal(1000), Decimal(tfr_pay), Decimal(lost), Decimal(arrears)
    ) == Decimal(left)
