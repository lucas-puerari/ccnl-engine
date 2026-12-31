"""The pay chain counts the increments across a change of cadence.

Turismo Confesercenti pubblici esercizi (renewal of 18 July 2018, CNEL
90033, PDF p. 64): a service from 1 March 2012 matures its increments on
1 March 2015 and 2018 (36 months), 2022 and 2026 (48).  Level 4 33.05 EUR
(CNEL 246905 art. 164); level 5 32.54 EUR.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.seniority.definitions.models import PromotionRepricing
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL

_PE, _ = with_subsector(
    load_ccnl("turismo-confesercenti"), "pubblici_esercizi", None, level_code="4"
)
_RULES = _PE.parameters.seniority_increments
assert _RULES.cadence_change is not None
_REPRICING = _PE.model_copy(
    update={
        "parameters": _PE.parameters.model_copy(
            update={
                "seniority_increments": _RULES.model_copy(
                    update={
                        "on_promotion": PromotionRepricing(
                            at_next_increment=True,
                            provenance=_RULES.cadence_change.provenance,
                        )
                    }
                )
            }
        )
    }
)
_SINCE_2012 = SeniorityFact.since(date(2012, 3, 1), SenioritySource.PAYSLIP)


def _seniority(fact: SeniorityFact, month: date, ccnl: CCNL = _PE) -> Decimal:
    chain, _ = _resolve_chain(
        ccnl,
        ccnl.level_by_code("4"),
        Permanent(),
        month,
        worker=CHAIN_WORKER,
        service=replace(
            CHAIN_SENIORITY,
            months=fact.months_in_month(month.year, month.month),
            fact=fact,
        ),
    )
    return chain.seniority


@pytest.mark.parametrize(
    ("month", "amount"),
    [(date(2026, 2, 1), "99.15"), (date(2026, 3, 1), "132.20")],
)
def test_the_fourth_increment_matures_in_march_2026(month: date, amount: str) -> None:
    """36, 72, 120 and 168 months: the whole service at 48 would give three."""
    assert _seniority(_SINCE_2012, month) == Decimal(amount)


def test_zero_increment_months_do_not_fall_back_to_service_months() -> None:
    """Zero increment months pay nothing, despite 48 months of service."""
    chain, _ = _resolve_chain(
        _PE,
        _PE.level_by_code("4"),
        Permanent(),
        date(2026, 3, 1),
        worker=CHAIN_WORKER,
        service=replace(CHAIN_SENIORITY, months=48, increment_months=0),
    )
    assert chain.seniority == Decimal(0)


@pytest.mark.parametrize(
    ("month", "amount"),
    [(date(2026, 2, 1), "99.15"), (date(2026, 3, 1), "132.20")],
)
def test_earned_increments_add_the_next_across_the_change(
    month: date, amount: str
) -> None:
    """Three earned on 1 June 2025 (159 months), the fourth from March 2026."""
    fact = SeniorityFact(
        159,
        date(2025, 6, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(3, Decimal("99.15")),
    )
    assert _seniority(fact, month) == Decimal(amount)


@pytest.mark.parametrize(
    ("month", "amount"),
    [(date(2026, 2, 1), "97.62"), (date(2026, 3, 1), "132.20")],
)
def test_a_promotion_is_repriced_at_the_increment_across_the_change(
    month: date, amount: str
) -> None:
    """Promoted from 5 in January 2026: 3 x 32.54 until the fourth, then 4 x 33.05."""
    fact = SeniorityFact(
        0,
        date(2012, 3, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2026, 1, 1), "5"),
    )
    assert _seniority(fact, month, _REPRICING) == Decimal(amount)
