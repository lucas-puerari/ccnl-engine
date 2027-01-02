"""Area Chimica/Ceramica artigianato: the July bonus and the ratei of the extra month.

Signed text of 16 July 2024 (PDF a42631366ff4):

- art. 36 (p. 74), ceramica: in July "una gratifica feriale nella misura di 50 ore
  da calcolarsi sui minimi tabellari"; level D 1,621.73 x 50 / 173 = 468.71;
- art. 53 (p. 84), chimica and ceramica: "le frazioni di mese superiori a 15 giorni,
  daranno luogo alla maturazione di 1/12";
- arts. 107 and 116 (pp. 126, 132), tessile: "non inferiori a 2 settimane".
"""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _pay(kind: str, month: int, subsector: str | None, **facts: Any) -> Any:  # noqa: ANN401
    return run(
        kind,
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": WorkerCategory.OPERAIO,
        },
        employer={"subsector": subsector},
        **facts,
    )


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2025, 1, 1), "468.71"),
        (date(2010, 1, 1), "468.71"),  # the increments stay out
        (date(2026, 1, 1), "234.35"),  # six twelfths
        (date(2026, 3, 16), "156.24"),  # 16 days of March: four twelfths
        (date(2026, 3, 17), "117.18"),  # 15 days: three
    ],
)
def test_the_july_bonus_of_the_ceramica(hired: date, paid: str) -> None:
    """Fifty hours of the minimo, in twelfths from July to June."""
    result = _pay("regular", 7, "ceramica", hired=hired)
    found = [str(i.amount) for i in result.pay_items if "holiday_bonus" in i.item_id]
    assert found == [paid]


@pytest.mark.parametrize("subsector", [None, "occhialeria", "chimica", "vetro"])
def test_no_other_sector_has_the_july_bonus(subsector: str | None) -> None:
    """Art. 36 names the ceramica alone."""
    result = _pay("regular", 7, subsector)
    assert not [i for i in result.pay_items if "holiday_bonus" in i.item_id]


@pytest.mark.parametrize(
    ("subsector", "days", "paid"),
    [
        # 1,716.46 from October 2026: two twelfths, 286.08, or one.
        ("chimica", 16, "286.08"),
        ("chimica", 15, "143.04"),
        ("vetro", 15, "143.04"),
        # Level D 1,680.80 / 12.
        ("ceramica", 15, "140.07"),
        # 1,606.03: two weeks are enough.
        (None, 14, "267.67"),
        (None, 13, "133.84"),
    ],
)
def test_the_ratei_of_the_thirteenth(
    subsector: str | None, days: int, paid: str
) -> None:
    """Hired for the last days of November: that month and December, or one."""
    result = _pay("thirteenth", 12, subsector, hired=date(2026, 11, 31 - days))
    assert str(amount(result, "base_salary_2026-12-thirteenth")) == paid
