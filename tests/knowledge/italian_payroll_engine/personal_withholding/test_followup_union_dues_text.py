"""Signed union dues clauses and hand-calculated deductions."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_TPL = "autoferrotranvieri-internavigatori"
_TLC = "telecomunicazioni-asstel"
_WOOD = "legno-arredamento-federlegno"
_FOOD = "alimentari-federalimentare"
_START = date(2026, 1, 1)


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_transport_dues() -> None:
    """Level 175: (1257.77 + 539.62) x 0.7% = 12.58, not 13.34."""
    plain = run("regular", 7, ccnl=_TPL, employment={"level_code": "175"})
    dues = run(
        "regular",
        7,
        ccnl=_TPL,
        employment={"level_code": "175", "union_dues_from": _START},
    )
    assert plain.period_net - dues.period_net == Decimal("12.58")


@pytest.mark.census("telecomunicazioni-asstel")
def test_telecom_dues() -> None:
    """C1: (1948.73 minus 10.33 EDR) x 1% = 19.38, not 19.89."""
    plain = run("regular", 7, ccnl=_TLC, employment={"level_code": "C1"})
    dues = run(
        "regular",
        7,
        ccnl=_TLC,
        employment={"level_code": "C1", "union_dues_from": _START},
    )
    assert plain.period_net - dues.period_net == Decimal("19.38")


@pytest.mark.census("legno-arredamento-federlegno")
def test_wood_dues() -> None:
    """AE1: (1230.69 + 512.16 + 10.33 + 250) x 1% = 20.03.

    The firm has a second-level agreement: no guarantee element.
    """
    firm = {"second_level_premium": True}
    events = (BonusEvent(date(2026, 7, 1), Decimal(250)),)
    plain = run(
        "regular",
        7,
        ccnl=_WOOD,
        employment={"level_code": "AE1"},
        events=events,
        employer=firm,
    )
    dues = run(
        "regular",
        7,
        ccnl=_WOOD,
        employment={"level_code": "AE1", "union_dues_from": _START},
        events=events,
        employer=firm,
    )
    assert plain.paid_gross == Decimal("2003.18")
    assert plain.period_net - dues.period_net == Decimal("20.03")


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("roles", "expected"), [((), "17.56"), (("sales_representative",), "16.71")]
)
def test_food_dues(roles: tuple[str, ...], expected: str) -> None:
    """Level 4: (1445.65 + 519.99 [+100]) x 0.85% = 17.56 or 16.71."""
    worker = {
        "roles": frozenset(roles),
        "individual_elements": (
            IndividualElement(
                "production_premium_1991", Decimal(100), absorbable=False
            ),
        ),
    }
    plain = run("regular", 7, ccnl=_FOOD, employment=worker)
    dues = run(
        "regular", 7, ccnl=_FOOD, employment={**worker, "union_dues_from": _START}
    )
    assert plain.period_net - dues.period_net == Decimal(expected)


@pytest.mark.census("alimentari-federalimentare")
def test_sugar_dues() -> None:
    """Sugar: 0.8% of the INPS pay, 2091.79 rounded to 2092: 16.74.

    1445.65 + 519.99 + 10.33 + 78.84 and the fixed production premium of 36.98
    (punto 17, p. 217).
    """
    profile = {"subsector": "saccarifero"}
    plain = run("regular", 7, ccnl=_FOOD, employer=profile)
    dues = run(
        "regular",
        7,
        ccnl=_FOOD,
        employer=profile,
        employment={"union_dues_from": _START},
    )
    assert plain.paid_gross == Decimal("2091.79")
    assert plain.period_net - dues.period_net == Decimal("16.74")
