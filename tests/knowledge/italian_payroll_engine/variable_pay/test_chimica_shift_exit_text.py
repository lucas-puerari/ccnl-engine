"""Chimica art. 10 cc. 3-5: what a worker who leaves the shifts keeps.

Text of 19 July 2018, PDF p. 54: at 55 years the shift worker moved to day work for
good "manterrà, ad personam ed in cifra fissa, tanti quindicesimi dell'indennità di
turno media ultimamente percepita quanti sono gli anni complessivamente prestati in
turno nell'impresa con un massimo di 15 quindicesimi"; with 28 years of contributions
"la cifra ad personam come sopra calcolata sarà ridotta del 25%"; back on shifts "la
cifra maggiore assorbe la minore".

The caller works the sum out and states it as an ``IndividualElement``.  D1, 2,420.26 a
month, average of the 3x7 435.65:

- 55 years, fifteen on shifts or more: 435.65; ten, 435.65 x 10 / 15 = 290.43;
- 28 years of contributions, fifteen on shifts: 435.65 x 75% = 326.74.

It is pay of every month and of the tredicesima, and part of the TFR base.  Hired on 1
July the tredicesima has six twelfths: 217.83, 145.22 and 163.37.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.chimica_cases import HIRED, month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_KEPT = ["435.65", "290.43", "326.74"]
_IDS = ["fifteen-years", "ten-years", "contributions"]


def _pair(
    kept: str, number: int, *, kind: str = "regular", hired: date = HIRED
) -> tuple[PeriodResult, PeriodResult]:
    """Return the run with the element and that without it.

    Returns:
        The two payroll results.
    """
    element = IndividualElement(code="uscita_turni", monthly=Decimal(kept))
    return (
        month(
            number,
            kind=kind,
            hired=hired,
            employment={"individual_elements": (element,)},
        ),
        month(number, kind=kind, hired=hired),
    )


def _base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


@pytest.mark.parametrize("kept", _KEPT, ids=_IDS)
def test_the_sum_kept_is_pay_of_the_month(kept: str) -> None:
    """In the pay of September and in the TFR base, whole."""
    kept_on, day = _pair(kept, 9)

    assert kept_on.period_gross - day.period_gross == Decimal(kept)
    assert _base(kept_on) - _base(day) == Decimal(kept)


@pytest.mark.parametrize(
    ("kept", "half"),
    list(zip(_KEPT, ["217.83", "145.22", "163.37"], strict=True)),
    ids=_IDS,
)
def test_the_sum_kept_is_in_the_tredicesima(kept: str, half: str) -> None:
    """Whole after a year, six twelfths from 1 July; both in the TFR base."""
    for hired, amount in ((HIRED, kept), (date(2026, 7, 1), half)):
        kept_on, day = _pair(kept, 12, kind="thirteenth", hired=hired)

        assert kept_on.period_gross - day.period_gross == Decimal(amount)
        assert _base(kept_on) - _base(day) == Decimal(amount)
