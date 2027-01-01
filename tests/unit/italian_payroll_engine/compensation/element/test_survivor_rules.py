"""Pay-chain paths that require contextual rule selection."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.errors import MissingRuleError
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


def test_earned_increment_missing_price_has_seniority_context() -> None:
    """One retained 33.05 plus a new 33.05 would pay 66.10; missing price fails."""
    ccnl = load_ccnl("turismo-confesercenti")
    rules = ccnl.parameters.seniority_increments
    prices = dict(rules.amount_by_level)
    prices["4"] = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal("33.05")
            ),
        )
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={
                    "seniority_increments": rules.model_copy(
                        update={"amount_by_level": prices}
                    )
                }
            )
        }
    )
    fact = SeniorityFact(
        36,
        date(2025, 1, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal("33.05")),
    )
    with pytest.raises(MissingRuleError) as caught:
        _resolve_chain(
            ccnl,
            ccnl.level_by_code("4"),
            Permanent(),
            date(2026, 1, 1),
            worker=CHAIN_WORKER,
            service=replace(CHAIN_SENIORITY, months=72, increment_months=0, fact=fact),
        )
    assert caught.value.feature == "seniority"
    assert caught.value.ruleset == ccnl.meta.ccnl_id
    assert getattr(caught.value, "field", None) is None


def test_promotion_missing_price_has_seniority_context() -> None:
    """Three level-5 steps 97.62 reprice to four level-4 steps 132.20."""
    ccnl, _ = with_subsector(
        load_ccnl("turismo-confesercenti"), "pubblici_esercizi", None, level_code="4"
    )
    rules = ccnl.parameters.seniority_increments
    assert rules.cadence_change is not None
    prices = dict(rules.amount_by_level)
    prices["4"] = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal("33.05")
            ),
        )
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={
                    "seniority_increments": rules.model_copy(
                        update={
                            "amount_by_level": prices,
                            "on_promotion": PromotionRepricing(
                                at_next_increment=True,
                                provenance=rules.cadence_change.provenance,
                            ),
                        }
                    )
                }
            )
        }
    )
    fact = SeniorityFact(
        0,
        date(2012, 1, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2025, 1, 1), "5"),
    )
    with pytest.raises(MissingRuleError) as caught:
        _resolve_chain(
            ccnl,
            ccnl.level_by_code("4"),
            Permanent(),
            date(2026, 1, 1),
            worker=CHAIN_WORKER,
            service=replace(CHAIN_SENIORITY, months=168, increment_months=0, fact=fact),
        )
    assert caught.value.feature == "seniority"
    assert caught.value.ruleset == ccnl.meta.ccnl_id
    assert getattr(caught.value, "field", None) is None


def test_level_chain_missing_base_has_agreement_context() -> None:
    """Level 4's monthly minimum cannot be paid before its price starts in 2027."""
    ccnl = load_ccnl("turismo-confesercenti")
    level = ccnl.level_by_code("4").model_copy(
        update={
            "base_salary": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date(2027, 1, 1),
                        valid_until=None,
                        value=Decimal(1000),
                    ),
                )
            )
        }
    )
    with pytest.raises(MissingRuleError) as caught:
        _resolve_chain(
            ccnl,
            level,
            Permanent(),
            date(2026, 1, 1),
            worker=CHAIN_WORKER,
            service=CHAIN_SENIORITY,
        )
    assert caught.value.ruleset == ccnl.meta.ccnl_id
    assert caught.value.feature == "base_salary"
    assert getattr(caught.value, "field", None) is None
