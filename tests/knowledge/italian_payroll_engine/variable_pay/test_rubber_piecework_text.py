"""Gomma plastica, signed base Art. 22 (PDF pp. 47-49), piecework.

Art. 17 p. 44: I was 1,419.80 - 25.57 = 1,394.23 before 2021,
then 1,444.57 in 2022. Art. 22 c. 2 p. 47 starts from 8% plus
EUR 0.52 monthly; Norma transitoria 1 p. 50 preserves the profit at
both pay steps: 0.08 x (1394.23 + 6.50) / (1444.57 + 6.50)
= 0.077224668693. In 2026 the I minimum is 1,614.73: its full-month
floor is (1614.73 + 6.50) x 0.077224668693 = 125.20; 40/173 gives
28.95. The negative 6.50 deduction represents the original 0.52.
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from functools import partial
from pathlib import Path

import pytest

from italian_payroll_engine.events import PieceworkEvent
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

run = partial(
    _run,
    9,
    ccnl="gomma-plastica-federazione-gomma-plastica",
    level="I",
    hired=date(2026, 1, 1),
    company_premium=True,
)
_DAY = date(2026, 9, 30)


def test_the_monthly_minimum_with_the_fixed_addition() -> None:
    """The tariff fails without worker fault: add EUR 125.20."""
    result = run(PieceworkEvent(_DAY, Decimal(173), Decimal(0)))

    assert paid(result, "_piecework_minimum") == Decimal("125.20")


def test_a_short_month_scales_the_addition() -> None:
    """The re-proportioned monthly profit scales by 40/173 to 28.95."""
    result = run(PieceworkEvent(_DAY, Decimal(40), Decimal(0)))

    assert paid(result, "_piecework_minimum") == Decimal("28.95")


@pytest.mark.parametrize(("average", "least"), [("1.00", "36.00"), ("0.50", "28.95")])
def test_the_90_percent_of_the_quarter_before(average: str, least: str) -> None:
    """Art. 22 c. 17: 40 x 90% x 1.00 = 36; never below 28.95."""
    event = PieceworkEvent(
        _DAY, Decimal(40), Decimal(0), "settling", average_profit=Decimal(average)
    )

    assert paid(run(event), "_piecework_minimum") == Decimal(least)


def test_worker_paced_by_pieceworkers_receives_the_minimum() -> None:
    """Art. 22 c. 30 p. 50: paced workers earn the minimum too.

    'vincolati ... al ritmo di altri lavoratori retribuiti a cottimo ...
    in aggiunta alla paga base, la percentuale minima di cottimo'.
    """
    # The worker is paid by time, has no own tariff, and declares 40 paced hours.
    result = run(PieceworkEvent(_DAY, Decimal(40), Decimal(0)))
    assert paid(result, "_piecework_minimum") == Decimal("28.95")
    # Art. 22 c. 2 p. 47 and Norma transitoria 1 p. 50, via Art. 17 p. 44.
    share = (
        Decimal("0.08")
        * (Decimal("1394.23") + Decimal("6.50"))
        / (Decimal("1444.57") + Decimal("6.50"))
    )
    minimum = (Decimal("1614.73") + Decimal("6.50")) * share * 40 / 173
    assert round(minimum, 2) == Decimal("28.95")


def test_middle_level_keeps_the_reproportioned_share_in_2026() -> None:
    """F: Art. 17 p. 44 gives 1777.12 - 32 = 1745.12 and 1808.12.

    Art. 22 pp. 47, 50: 8% x (1745.12 + 6.50) / (1808.12 + 6.50)
    = 0.077222558993. The 2025 minima table p. 1 gives 2026 F =
    2021.12: the full-month floor is 2027.62 x that share = EUR 156.58.
    """
    middle = partial(run, level="F")
    result = middle(PieceworkEvent(_DAY, Decimal(173), Decimal(0)))
    assert paid(result, "_piecework_minimum") == Decimal("156.58")


@pytest.mark.parametrize(
    ("level", "minima", "floor"),
    [
        ("I", ("1394.23", "1419.80", "1444.57"), "112.06"),
        ("F", ("1745.12", "1777.12", "1808.12"), "140.13"),
    ],
)
def test_both_increases_preserve_the_whole_monthly_profit(
    level: str, minima: tuple[str, str, str], floor: str
) -> None:
    """Art. 17 p. 44; Art. 22 pp. 47, 50: the addition survives both steps.

    I: (1419.80 - 25.57 + 6.50) x 8% = 112.0584 -> 112.06.
    F: (1777.12 - 32.00 + 6.50) x 8% = 140.1296 -> 140.13.
    Test the rule at each printed minimum: pay tables only start in 2023.
    """
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/agreement"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    agreement = json.loads(path.read_text())
    periods = agreement["work_rules"]["piecework"]["minimum_by_level"][level]["periods"]
    for minimum, period in zip(minima, periods, strict=True):
        whole_profit = (Decimal(minimum) + Decimal("6.50")) * Decimal(period["value"])
        assert round(whole_profit, 2) == Decimal(floor)


def test_eighty_percent_of_the_lost_profit_is_retained() -> None:
    """Art. 22 c. 22: 100 lost yields 80 monthly, 9/12 x 80 in September's 13th."""
    retained = IndividualElement("ad_personam_cottimo", Decimal(100) * Decimal("0.80"))
    for thirteenth in (False, True):
        held = run(elements=(retained,), thirteenth=thirteenth)
        plain = run(thirteenth=thirteenth)

        expected = Decimal(60) if thirteenth else Decimal(80)
        assert held.period_gross - plain.period_gross == expected
        assert (
            sum(
                (
                    i.amount
                    for i in held.pay_items
                    if "ad_personam_cottimo" in i.item_id
                ),
                Decimal(0),
            )
            == expected
        )
