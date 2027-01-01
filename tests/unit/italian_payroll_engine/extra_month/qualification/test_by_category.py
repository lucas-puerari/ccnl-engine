"""The accrual clause of a category: Lavanderie industriali arts. 111 and 120.

Operai: a fraction of at least two weeks counts whole (art. 111); impiegati:
a fraction over 15 days (art. 120).  ``accrual_rule`` holds the clause of
the categories not listed; an unknown category reads no clause.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.qualification.services import (
    MISSING_ACCRUAL_PROVENANCE,
    month_accrual_rule,
    worker_accrual_rule,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_SOURCE = RuleProvenance(status=ProvenanceStatus.ASSUMED, note="test")
_OPERAI = ExtraMonthAccrualRule(
    min_days=14, comparison=AccrualComparison.AT_LEAST, provenance=_SOURCE
)
_OTHERS = ExtraMonthAccrualRule(
    min_days=15, comparison=AccrualComparison.MORE_THAN, provenance=_SOURCE
)


def _ccnl(generic: ExtraMonthAccrualRule | None) -> CCNL:
    ccnl = load_ccnl("commercio-confcommercio")
    params = ccnl.parameters.model_copy(
        update={
            "accrual_rule": generic,
            "accrual_rule_by_category": {WorkerCategory.OPERAIO: _OPERAI},
        }
    )
    return ccnl.model_copy(update={"parameters": params})


def test_a_listed_category_reads_its_clause() -> None:
    """The operaio reads art. 111, under its own rule id."""
    rule = month_accrual_rule(_ccnl(_OTHERS), WorkerCategory.OPERAIO)
    assert (rule.min_days, rule.comparison) == (14, AccrualComparison.AT_LEAST)
    assert rule.rule.endswith("accrual_rule_by_category[operaio]")


def test_another_category_reads_the_generic_clause() -> None:
    """The impiegato reads ``accrual_rule``."""
    rule = month_accrual_rule(_ccnl(_OTHERS), WorkerCategory.IMPIEGATO)
    assert (rule.min_days, rule.comparison) == (15, AccrualComparison.MORE_THAN)
    assert rule.rule.endswith("parameters.accrual_rule")


def test_an_unknown_category_or_no_generic_clause_reads_none() -> None:
    """Without the category, or without a clause for it, the default is missing."""
    assert month_accrual_rule(_ccnl(_OTHERS)).provenance is MISSING_ACCRUAL_PROVENANCE
    missing = month_accrual_rule(_ccnl(None), WorkerCategory.IMPIEGATO)
    assert missing.provenance is MISSING_ACCRUAL_PROVENANCE


def test_the_level_fixes_the_category_when_not_declared() -> None:
    """A declared category wins; else the level's; else none."""
    ccnl = _ccnl(_OTHERS)
    level = ccnl.levels[0]
    fixed = level.model_copy(update={"category": WorkerCategory.OPERAIO})
    with_level = ccnl.model_copy(update={"levels": (fixed, *ccnl.levels[1:])})
    assert worker_accrual_rule(with_level, fixed.code, None).min_days == 14
    assert worker_accrual_rule(with_level, fixed.code, "impiegato").min_days == 15
    unknown = worker_accrual_rule(ccnl, "no-such-level", None)
    assert unknown.provenance is MISSING_ACCRUAL_PROVENANCE
