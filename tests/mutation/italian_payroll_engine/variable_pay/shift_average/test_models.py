"""The two parts of a shift average, of which a clause may state one."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.variable_pay.shift_average.models import ShiftAverage
from italian_payroll_engine.variable_pay.shift_average.rules import (
    extra_month_average,
    monthly_average,
)
from tests.mutation.italian_payroll_engine.variable_pay.shift_average.test_rules import (  # noqa: E501
    shift_allowance,
    shift_request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL

_CHIMICA = load_ccnl("chimica-farmaceutica-federchimica")
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(100), allowances=())
_RATES = {"turno_3x7": "0.1"}


def _ccnl(**parts: object) -> CCNL:
    rules = _CHIMICA.work_rules
    assert rules is not None
    source = rules.shift_averages[0].provenance
    clause = ShiftAverage.model_validate({**parts, "provenance": source})
    held = rules.model_copy(update={"shift_averages": (clause,)})
    return _CHIMICA.model_copy(update={"work_rules": held})


@pytest.mark.parametrize(
    ("parts", "month", "thirteenth"),
    [
        ({"rates": _RATES}, "110", "0"),
        ({"thirteenth_rates": _RATES}, "0", "110"),
        ({"rates": _RATES, "thirteenth_rates": _RATES}, "110", "110"),
    ],
    ids=["days-off", "tredicesima", "both"],
)
def test_a_part_left_out_pays_nothing(
    parts: dict[str, object], month: str, thirteenth: str
) -> None:
    """A tenth of 1,100 in the part the clause states, zero in the other."""
    ccnl, request = _ccnl(**parts), shift_request("turno_3x7")
    chain = extra_month_average(_CHAIN, ccnl, request, "thirteenth", Decimal(1))

    assert monthly_average(_CHAIN, ccnl, request) == Decimal(month)
    assert sum((v for _, v in chain.allowances), Decimal(0)) == Decimal(thirteenth)


@pytest.mark.parametrize(
    ("kind", "months", "amount"),
    [
        ("thirteenth", None, "80"),
        ("thirteenth", 3, "20"),
        ("fourteenth", 6, "40"),
        ("fourteenth", 12, "80"),
        ("regular", 3, "80"),
    ],
)
def test_a_monthly_indemnity_by_the_months_on_shifts(
    kind: str, months: int | None, amount: str
) -> None:
    """80.00 of the listed code by twelfths, the 50.00 of another as it is."""
    elements = tuple(
        (shift_allowance(code), Decimal(value))
        for code, value in (("TURNO", 80), ("MENSA", 50))
    )
    chain = MonthlyPayChain(
        base=Decimal(1000), seniority=Decimal(0), allowances=elements
    )
    ccnl = _ccnl(monthly_allowances={"TURNO"})
    request = shift_request("turno_3x7", months=months)
    paid = extra_month_average(chain, ccnl, request, kind, Decimal(1))

    assert [value for _, value in paid.allowances] == [Decimal(amount), Decimal(50)]


@pytest.mark.parametrize("parts", [{}, {"rates": {}, "thirteenth_rates": {}}])
def test_a_clause_without_a_rate_is_refused(parts: dict[str, object]) -> None:
    """Neither the days off nor the tredicesima: the clause says nothing."""
    with pytest.raises(ValidationError, match="needs rates, thirteenth_rates or"):
        _ccnl(**parts)
