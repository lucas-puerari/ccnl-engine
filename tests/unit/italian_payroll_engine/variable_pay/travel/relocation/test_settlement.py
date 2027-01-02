"""D.P.R. 51/2009 art. 14 c. 5: 1,500.00 once with the family, 775.00 without."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.relocation.rules import relocated
from tests.unit.italian_payroll_engine.variable_pay.travel.test_daily_share import _trip

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_TERMS = TravelTerms(
    present(load_ccnl("forze-polizia-ordinamento-civile").work_rules).travel_allowance,
    "ccnl/police",
    hourly=cast("HourlyTerms", SimpleNamespace(level_code="AGENTE")),
)


@pytest.mark.parametrize(
    ("adults", "children", "amount"),
    [(0, 0, "775"), (1, 0, "1500"), (0, 1, "1500"), (1, 3, "1500")],
)
def test_the_family_sets_the_amount_paid_once(
    adults: int, children: int, amount: str
) -> None:
    """Whatever the days of the transfer and however large the family."""
    moved = relocated(
        _trip(relocation=True, days=4, dependants=adults, dependent_children=children),
        _TERMS,
    )

    assert (moved.days, moved.daily_amount) == (1, Decimal(amount))
    assert (moved.dependants, moved.dependent_children) == (0, 0)


def test_a_stated_amount_and_a_mission_are_left_alone() -> None:
    """The caller's amount wins; a mission is paid by its hours."""
    stated = _trip(relocation=True, days=2, daily_amount=Decimal(50))
    mission = _trip(mission_hours=Decimal(10))

    assert relocated(stated, _TERMS) is stated
    assert relocated(mission, _TERMS) is mission


def test_a_transfer_before_the_decree_names_the_rule() -> None:
    """The decree is in force from 26 May 2009."""
    first = _trip(relocation=True, event_date=date(2009, 5, 26))
    assert relocated(first, _TERMS).daily_amount == Decimal(775)

    before = _trip(relocation=True, event_date=date(2009, 5, 25))
    with pytest.raises(MissingRuleError) as error:
        relocated(before, _TERMS)
    assert (error.value.feature, error.value.ruleset) == (
        "travel_allowance",
        "ccnl/police",
    )
