"""The two parts of a shift average, of which a clause may state one."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.shift_average.models import ShiftAverage
from italian_payroll_engine.variable_pay.shift_average.rules import (
    extra_month_average,
    ferie_average,
    ferie_by_twelfths,
    monthly_average,
    notice_average,
    with_days_off,
)
from tests.unit.italian_payroll_engine.variable_pay.shift_average.test_rules import (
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


_NIGHT = {"rates": _RATES, "ferie_rates": {"turno_3x7": "0.3"}}


@pytest.mark.parametrize(
    ("parts", "share", "leave", "notice"),
    [
        ({"rates": _RATES}, None, "110", "110"),
        ({"rates": _RATES}, "0.5", "110", "110"),
        ({"thirteenth_rates": _RATES}, None, "0", "0"),
        (_NIGHT, None, "330", "330"),
        (_NIGHT, "0.5", "165", "330"),
        (_NIGHT, "0", "0", "330"),
        ({"rates": {"turno_3x7": "0.4"}, "ferie_rates": _RATES}, None, "110", "440"),
    ],
    ids=["days-off", "no-twelfths", "tredicesima", "whole", "half", "none", "less"],
)
def test_the_ferie_and_the_notice_have_their_own_share(
    parts: dict[str, object], share: str | None, leave: str, notice: str
) -> None:
    """Of 1,100: by twelfths of the year in the ferie, whole in the notice."""
    ccnl, request = _ccnl(**parts), shift_request("turno_3x7", share=share)

    assert ferie_average(_CHAIN, ccnl, request) == Decimal(leave)
    assert notice_average(_CHAIN, ccnl, request) == Decimal(notice)


def test_only_a_role_of_the_ferie_has_twelfths() -> None:
    """A clause with them, for another role, and one without."""
    held, other = shift_request("turno_3x7"), shift_request("turno_2x7")

    assert ferie_by_twelfths(_ccnl(**_NIGHT), held)
    assert not ferie_by_twelfths(_ccnl(**_NIGHT), other)
    assert not ferie_by_twelfths(_ccnl(rates=_RATES), held)


def test_an_agreement_without_the_clause_has_no_ferie_share() -> None:
    """Commercio has no shift average."""
    ccnl, request = load_ccnl("commercio-confcommercio"), shift_request("turno_3x7")

    assert ferie_average(_CHAIN, ccnl, request) == 0
    assert notice_average(_CHAIN, ccnl, request) == 0
    assert not ferie_by_twelfths(ccnl, request)


@pytest.mark.parametrize(
    ("parts", "share", "paid"),
    [
        (_NIGHT, None, "35.20"),
        (_NIGHT, "0", "5.03"),
        ({"thirteenth_rates": _RATES, "ferie_rates": _RATES}, None, "10.06"),
        ({"thirteenth_rates": _RATES, "ferie_rates": _RATES}, "0", "0"),
    ],
    ids=["both", "holiday-alone", "ferie-alone", "none"],
)
def test_the_ferie_taken_and_a_holiday_add_up(
    parts: dict[str, object], share: str | None, paid: str
) -> None:
    """Two days of ferie of 330 / 21.875 and a holiday of 110 / 21.875."""
    ferie = LeaveTakenEvent(date(2026, 12, 9), LeaveBucket.FERIE, Decimal(2))
    request = shift_request("turno_3x7", share=share, events=(ferie,))
    day = frozenset({date(2026, 12, 8)})
    chain = with_days_off(
        _CHAIN, _ccnl(**parts), request, date(2026, 12, 31), _CHAIN, day
    )

    assert sum((v for _, v in chain.allowances), Decimal(0)) == Decimal(paid)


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
