"""The art. 221 minimum of the Commercio staff paid by commission.

OV1 in March 2026: paga base 1187.00, minimum 1.05 x 1187.00 = 1246.35.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.variable_pay.commission.guarantee.services import (
    COMMISSION_GUARANTEE,
    GUARANTEE_OF_ABSENCE,
    with_commission_guarantee,
)
from italian_payroll_engine.variable_pay.commission.models import CommissionGuarantee

_COMMERCIO = load_ccnl("commercio-confcommercio")
_MARCH = date(2026, 3, 15)


def _paid(
    fixed: Decimal | None,
    commissions: str,
    share: str = "1",
    *,
    regular: bool = True,
    ccnl_id: str = "commercio-confcommercio",
    level: str = "OV1",
) -> tuple[Decimal, Decimal | None]:
    ccnl = _COMMERCIO if ccnl_id == "commercio-confcommercio" else load_ccnl(ccnl_id)
    paid = with_commission_guarantee(
        ccnl,
        level,
        _MARCH,
        fixed,
        Decimal(commissions),
        Decimal(share),
        regular=regular,
    ).level_by_code(level)
    top_up = [a for a in paid.fixed_allowances if a.code == COMMISSION_GUARANTEE]
    return (
        paid.base_salary.value_at(_MARCH),
        top_up[0].monthly.value_at(_MARCH) if top_up else None,
    )


@pytest.mark.parametrize(
    ("fixed", "commissions", "share", "top_up"),
    [
        ("1187.00", "30", "1", "29.35"),
        ("1000", "30", "1", "216.35"),
        ("1187.00", "10", "0.5", "19.68"),
        ("1187.00", "59.35", "1", None),
        ("1187.00", "300", "1", None),
    ],
    ids=["table-short", "below-table", "part-time-half", "just-met", "met"],
)
def test_the_month_is_topped_up_to_105_percent(
    fixed: str, commissions: str, share: str, top_up: str | None
) -> None:
    """1246.35 less the fixed part paid and the commissions of the month."""
    base, paid = _paid(Decimal(fixed), commissions, share)
    assert base == Decimal(fixed)
    assert paid == (None if top_up is None else Decimal(top_up))


def test_a_guarantee_of_exactly_the_table_is_allowed_but_less_is_not() -> None:
    """ASSIV art. 34 guarantees 100%, not the Commercio 105%."""
    source = load_ccnl("vigilanza-privata-assiv").work_rules
    assert source is not None
    assert source.commission_guarantee is not None
    clause = source.commission_guarantee
    assert clause.share == Decimal(1)
    with pytest.raises(ValueError, match="greater than or equal to 1"):
        CommissionGuarantee(share=Decimal("0.99"), provenance=clause.provenance)


def test_an_extra_month_pays_the_fixed_part_without_top_up() -> None:
    """A tredicesima pays the agreed fixed part, the minimum is monthly."""
    assert _paid(Decimal(1000), "0", regular=False) == (Decimal(1000), None)


def test_no_fixed_part_and_no_commission_leaves_the_table() -> None:
    """A fixed-only worker is paid the table of the level."""
    assert _paid(None, "0") == (Decimal("1187.00"), None)


def test_a_commission_needs_the_fixed_part() -> None:
    """Unstated, a month with commissions stops: no silent table."""
    with pytest.raises(MissingRequiredFactError, match="fixed_part"):
        _paid(None, "30")


def test_a_ccnl_without_the_rule_rejects_a_fixed_part() -> None:
    """Only a CCNL with such a minimum reads the fixed part."""
    with pytest.raises(InvalidInputError, match="sets no fixed part"):
        _paid(Decimal(1000), "0", ccnl_id="metalmeccanico-federmeccanica", level="D1")


def test_a_ccnl_without_the_rule_ignores_commissions() -> None:
    """Without the rule and the fixed part the CCNL is unchanged."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    same = with_commission_guarantee(
        ccnl, "D1", _MARCH, None, Decimal(30), Decimal(1), regular=True
    )
    assert same is ccnl


@pytest.mark.parametrize(
    ("suspensions", "within", "apart"),
    [
        pytest.param(None, "49.35", None, id="the-paid-absences"),
        pytest.param("30", "29.35", "20.00", id="more-in-the-tfr"),
    ],
)
def test_the_part_of_the_minimum_the_tfr_base_holds(
    suspensions: str | None, within: str, apart: str | None
) -> None:
    """59.35 short, 10 of it paid with the absences; the TFR base holds them all."""
    paid = with_commission_guarantee(
        _COMMERCIO,
        "OV1",
        _MARCH,
        Decimal(1187),
        Decimal(0),
        Decimal(1),
        regular=True,
        paid_absences=Decimal(10),
        suspensions=None if suspensions is None else Decimal(suspensions),
    ).level_by_code("OV1")
    added = {
        a.code: (a.monthly.value_at(_MARCH), a.tfr_relevant)
        for a in paid.fixed_allowances
        if a.code in {COMMISSION_GUARANTEE, GUARANTEE_OF_ABSENCE}
    }

    expected = {COMMISSION_GUARANTEE: (Decimal(within), True)}
    if apart is not None:
        expected[GUARANTEE_OF_ABSENCE] = (Decimal(apart), False)
    assert added == expected


def test_the_top_up_follows_neither_part_time_nor_apprenticeship() -> None:
    """It is already measured on the hours of the worker."""
    paid = with_commission_guarantee(
        _COMMERCIO,
        "OV1",
        _MARCH,
        Decimal(1187),
        Decimal(0),
        Decimal(1),
        regular=True,
    ).level_by_code("OV1")
    (top_up,) = [a for a in paid.fixed_allowances if a.code == COMMISSION_GUARANTEE]

    assert top_up.part_time_proportionable is False
    assert top_up.apprenticeship_pct_relevant is False


def test_a_rejected_fixed_part_names_the_field() -> None:
    """The error points at the fact stated."""
    with pytest.raises(InvalidInputError) as error:
        _paid(Decimal(1000), "0", ccnl_id="metalmeccanico-federmeccanica", level="D1")

    assert (error.value.field, error.value.feature) == (
        "CommissionFacts.fixed_part",
        "base_salary",
    )


def test_the_annual_floor_keeps_the_table_the_fixed_part_replaces() -> None:
    """A producer's floor is measured on the table, not on the fixed part."""
    assiv = load_ccnl("vigilanza-privata-assiv")
    table = assiv.level_by_code("4").base_salary.value_at(_MARCH)
    paid = with_commission_guarantee(
        assiv, "4", _MARCH, Decimal(1000), Decimal(0), Decimal(1), regular=False
    )
    work = paid.work_rules

    assert work is not None
    assert work.commission_guarantee is not None
    assert work.commission_guarantee.annual_floor_minimum == table
    assert paid.level_by_code("4").base_salary.value_at(_MARCH) == Decimal(1000)
