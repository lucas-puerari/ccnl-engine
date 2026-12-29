"""Gomma plastica, signed base Art. 26 (PDF p. 58), retained shift premium.

For more than twenty years on two or three shifts, six months permanently
on days, the caller states the three-year average lost monthly premium.
A loss of EUR 100 yields EUR 80 monthly; the signed base Art. 57 (p. 87)
includes the ad personam for shifts in the TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.inputs import IndividualElement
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


def test_eighty_percent_of_lost_shift_pay_survives() -> None:
    """The caller's EUR 100 three-year loss is multiplied by 80%."""
    retained = IndividualElement("ad_personam_turni", Decimal(100) * Decimal("0.80"))
    held, plain = run(elements=(retained,)), run()

    assert held.period_gross - plain.period_gross == Decimal(80)
    assert sum(
        (item.amount for item in held.pay_items if "ad_personam_turni" in item.item_id),
        Decimal(0),
    ) == Decimal(80)
    (held_tfr,) = (d for d in held.decisions if d.capability == "tfr")
    (plain_tfr,) = (d for d in plain.decisions if d.capability == "tfr")
    assert Decimal(str(held_tfr.inputs["base"])) - Decimal(
        str(plain_tfr.inputs["base"])
    ) == Decimal(80)
