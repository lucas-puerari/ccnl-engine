"""Comunicazione artigianato: PMI tables, quadri allowance and trasferta cap.

Verbale integrativo of 25 November 2024 (pp. 2-3): level 4 from 1 November
2026 is 1,848.56 in the artisan table, 1,867.56 in the PMI one.  Art. 71:
the indennità di funzione of 51.65 absorbs the absorbable superminimo up to
half of it, 25.82: a superminimo of 40 leaves 25.83, one of 10 leaves 41.65.
Art. 53: 10.00 a trasferta day, at most ten days a month: blocks of 6, 6
and 2 days pay 60.00, 40.00 and nothing.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.rules import capped

pytestmark = pytest.mark.legal_scenario

_CCNL = "comunicazione-artigianato-confartigianato"


def test_level_1a_is_the_quadri() -> None:
    """Art. 24: 'Profili: quadri'."""
    level = load_ccnl(_CCNL).level_by_code("1A")

    assert level.category is WorkerCategory.QUADRO


def _trip(day: int, days: int, amount: Decimal | None = None) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        date(2026, 11, day),
        days,
        True,
        "none",
        distance_km=Decimal(60),
        tfr_base="none",
        daily_amount=amount,
    )


def test_an_absorption_share_needs_the_absorption() -> None:
    """``absorbed_share`` caps an absorption the allowance must have."""
    allowance = load_ccnl(_CCNL).level_by_code("1A").fixed_allowances[0]

    with pytest.raises(ValidationError, match="narrowed absorption"):
        Allowance.model_validate(
            allowance.model_dump()
            | {
                "absorbed_by_individual_excess": False,
                "absorbed_by_absorbable_only": False,
            }
        )


def test_a_copied_event_is_found_by_equality() -> None:
    """An event equal to one of the run counts the days of those before it."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    first, second = _trip(3, 8), _trip(17, 6)
    terms = TravelTerms(rules.travel_allowance, _CCNL, events=(first, second))

    paid, daily = capped(replace(second), terms, Decimal(10))
    alone, _ = capped(_trip(20, 12), terms, Decimal(10))

    assert (paid.days, daily) == (2, Decimal(10))
    assert alone.days == 10
