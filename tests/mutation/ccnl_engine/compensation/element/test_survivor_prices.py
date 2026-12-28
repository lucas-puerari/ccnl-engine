"""Stated increments and promoted increments use the worker's price table."""

from datetime import date
from decimal import Decimal

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.services import _resolve_chain
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import Permanent
from ccnl_engine.seniority.definitions import PromotionRepricing
from ccnl_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from ccnl_engine.working_time.subsector.rules import with_subsector


def test_earned_increment_uses_employees_category_price() -> None:
    """Retained 11 + employee level-2 29.44 = 40.44; base 2009.35 + 160."""
    ccnl = load_ccnl("cooperative-consorzi-agricoli")
    fact = SeniorityFact(
        23,
        date(2025, 12, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal(11)),
    )
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("2"),
        Permanent(),
        date(2026, 1, 1),
        seniority_months=24,
        increment_months=0,
        seniority=fact,
        worker_category=WorkerCategory.IMPIEGATO,
    )
    assert scaling is None
    assert (
        chain.base,
        chain.seniority,
        tuple((a.code, v) for a, v in chain.allowances),
        chain.limitations,
    ) == (Decimal("2009.35"), Decimal("40.44"), (("IND_FUNZIONE_2", Decimal(160)),), ())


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
        seniority_months=24,
        increment_months=0,
        seniority=fact,
        worker_category=WorkerCategory.OPERAIO,
        roles=frozenset({"qualified_super"}),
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
        seniority_months=168,
        increment_months=0,
        seniority=fact,
        roles=frozenset({"qualified_super"}),
    )
    assert scaling is None
    assert chain.seniority == Decimal("177.76")
    assert chain.base == Decimal("1652.69")
    assert tuple((a.code, v) for a, v in chain.allowances) == ()
    assert chain.limitations == ()
