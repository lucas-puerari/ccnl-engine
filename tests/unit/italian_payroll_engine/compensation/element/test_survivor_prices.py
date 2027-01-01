"""Stated increments and promoted increments use the worker's price table."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.category.models import WorkerCategory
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


def test_earned_increment_uses_employees_category_price() -> None:
    """Retained 11 + employee level-3 26.86 = 37.86; base 1849.52."""
    ccnl = load_ccnl("cooperative-consorzi-agricoli")
    fact = SeniorityFact(
        23,
        date(2025, 12, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal(11)),
    )
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("3"),
        Permanent(),
        date(2026, 1, 1),
        worker=replace(CHAIN_WORKER, category=WorkerCategory.IMPIEGATO),
        service=replace(CHAIN_SENIORITY, months=24, increment_months=0, fact=fact),
    )
    assert scaling is None
    assert (
        chain.base,
        chain.seniority,
        tuple((a.code, v) for a, v in chain.allowances),
        chain.limitations,
    ) == (Decimal("1849.52"), Decimal("37.86"), (), ())


def test_earned_increment_uses_qualified_role_price() -> None:
    """Agriculture: retained 11 + qualified-super 11.93 = 22.93, base 1330.25."""
    ccnl = load_ccnl("operai-agricoli-florovivaisti")
    fact = SeniorityFact(
        23,
        date(2025, 12, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal(11)),
    )
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("Area2"),
        Permanent(),
        date(2026, 1, 1),
        worker=replace(
            CHAIN_WORKER,
            roles=frozenset({"qualified_super"}),
            category=WorkerCategory.OPERAIO,
        ),
        service=replace(CHAIN_SENIORITY, months=24, increment_months=0, fact=fact),
    )
    assert scaling is None
    assert (chain.base, chain.seniority, chain.allowances, chain.limitations) == (
        Decimal("1330.25"),
        Decimal("22.93"),
        (),
        (),
    )


def test_promotion_reprices_at_role_price() -> None:
    """Tourism: base 1652.69; three 32.54 steps become four 44.44 = 177.76."""
    ccnl, _ = with_subsector(
        load_ccnl("turismo-confesercenti"), "pubblici_esercizi", None, level_code="4"
    )
    rules = ccnl.parameters.seniority_increments
    assert rules.cadence_change is not None
    role_price = rules.amount_by_level["4"].model_copy(
        update={
            "periods": (
                rules
                .amount_by_level["4"]
                .periods[-1]
                .model_copy(update={"value": Decimal("44.44")}),
            )
        }
    )
    rules = rules.model_copy(
        update={
            "on_promotion": PromotionRepricing(
                at_next_increment=True, provenance=rules.cadence_change.provenance
            ),
            "amount_by_level_by_role": {"qualified_super": {"4": role_price}},
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"seniority_increments": rules}
            )
        }
    )
    fact = SeniorityFact(
        0,
        date(2012, 3, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2026, 1, 1), "5"),
    )
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("4"),
        Permanent(),
        date(2026, 3, 1),
        worker=replace(CHAIN_WORKER, roles=frozenset({"qualified_super"})),
        service=replace(CHAIN_SENIORITY, months=168, increment_months=0, fact=fact),
    )
    assert scaling is None
    assert chain.seniority == Decimal("177.76")
    assert chain.base == Decimal("1652.69")
    assert tuple((a.code, v) for a, v in chain.allowances) == ()
    assert chain.limitations == ()
