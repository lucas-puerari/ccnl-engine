"""Poste arts. 71-73 and 75-78, pp. 143-148: the allowances of a task.

A day of effective service: postmen 0.58 (art. 72), single operators 2.00
(art. 73), aircraft side 6.20 (art. 75 V), counters 3.43 and delivery 40% less,
2.058 (art. 76).  Art. 77 leaves the indennità di relazione to the parties:
agreement of 3 December 2024, from 1 July 2025, 5.50 for the front end, which
holds the cash allowance, 6.00 for the consultants and 9.00 for the mobile
ones.  Travelling staff, an hour: 2.30, 2.42 for the shift leader (art. 75 I).
Art. 71: 3,000 a year for some A1, 250.00 a month.

Art. 78 counts in the TFR the cash, postmen and travelling allowances, not the
others.  September 2026 (annex 9, p. 177): E 1,732.80, D 1,890.15, C 1,957.42,
B 2,082.11, A1 2,595.47 and 333.33.  Postman: (1,732.80 + 11.60) / 13.5 =
129.21.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"


def _gross_and_tfr(
    level: str, role: str | None, tasks: dict[str, Decimal] | None = None
) -> tuple[Decimal, Decimal]:
    worker: dict[str, object] = {"level_code": level}
    if role is not None:
        worker["roles"] = frozenset({role})
    if tasks is not None:
        worker["assigned_tasks"] = tasks
    result = run(
        "regular",
        9,
        ccnl=_AGREEMENT,
        employment=worker,
        facts={"presence_days": 20},
    )
    (tfr,) = [i.amount for i in result.pay_items if i.kind == "tfr_accrual_item"]
    return result.period_gross, tfr


@pytest.mark.parametrize(
    ("level", "role", "gross", "tfr"),
    [
        ("E", "portalettere", "1744.40", "129.21"),
        ("C", "sportello_cassa", "2026.02", "150.08"),
        ("D", "recapito_valori", "1931.31", "143.06"),
        ("C", "monoperatore", "1997.42", "144.99"),
        ("D", "sottobordo_aeroportuale", "2014.15", "149.20"),
        ("C", "operatore_front_end", "2067.42", "150.08"),
        ("C", "consulente_finanziario_business", "2077.42", "144.99"),
        ("B", "consulente_mobile", "2262.11", "154.23"),
    ],
    ids=[
        "postman",
        "counter",
        "counter-delivery",
        "single-operator",
        "ramp",
        "front-end",
        "consultant",
        "mobile-consultant",
    ],
)
def test_twenty_days_of_an_allowance(
    level: str, role: str, gross: str, tfr: str
) -> None:
    """20 x 0.58, 3.43, 2.058, 2.00, 6.20, 5.50, 6.00 and 9.00 on the month."""
    assert _gross_and_tfr(level, role) == (Decimal(gross), Decimal(tfr))


@pytest.mark.parametrize(
    ("task", "gross", "tfr"),
    [
        ("servizi_viaggianti_ore", "2120.15", "157.05"),
        ("servizi_viaggianti_ore_capoturno", "2132.15", "157.94"),
    ],
    ids=["staff", "shift-leader"],
)
def test_a_hundred_hours_of_a_travelling_service(
    task: str, gross: str, tfr: str
) -> None:
    """Art. 75 I: 100 x 2.30 and 100 x 2.42, in the TFR."""
    paid = _gross_and_tfr("D", None, {task: Decimal(100)})
    assert paid == (Decimal(gross), Decimal(tfr))


def test_the_position_allowance_of_an_a1() -> None:
    """Art. 71: 250.00 on 2,928.80, out of the TFR, 2,928.80 / 13.5 = 216.95."""
    paid = _gross_and_tfr("A1", "posizione_complessa")
    assert paid == (Decimal("3178.80"), Decimal("216.95"))
