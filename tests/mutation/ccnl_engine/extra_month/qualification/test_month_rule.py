"""The month rule built from the stored clause, its earlier clause and its 14th."""

from __future__ import annotations

from datetime import date

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.models import AccrualComparison
from ccnl_engine.extra_month.models import DEFAULT_MONTH_ACCRUAL_RULE, MonthAccrualRule
from ccnl_engine.extra_month.qualification.services import (
    MISSING_ACCRUAL_PROVENANCE,
    accrual_rule_id,
    month_accrual_rule,
)

_RECAPITO = load_ccnl("recapito-corrispondenza-fise")
_ID = "ccnl/recapito-corrispondenza-fise:parameters.accrual_rule"
_NAME = "CCNL " + _RECAPITO.meta.name


def test_the_rule_id_names_the_ruleset() -> None:
    """``<ruleset>:parameters.accrual_rule``."""
    assert accrual_rule_id(_RECAPITO) == _ID


def test_the_stored_clause_and_its_fourteenth_become_month_rules() -> None:
    """Every field of the stored clause reaches the month rule."""
    stored = _RECAPITO.parameters.accrual_rule
    assert stored is not None
    assert stored.fourteenth is not None
    fourteenth = MonthAccrualRule(
        min_days=15,
        source=f"{_NAME}: Art. 41 c. 3",
        comparison=AccrualComparison.MORE_THAN,
        rule=_ID,
        provenance=stored.fourteenth.provenance,
    )
    assert month_accrual_rule(_RECAPITO) == MonthAccrualRule(
        min_days=15,
        source=f"{_NAME}: Art. 40 c. 2",
        comparison=AccrualComparison.MORE_THAN,
        working_days=True,
        rule=_ID,
        provenance=stored.provenance,
        fourteenth=fourteenth,
    )


def test_an_earlier_clause_is_built_likewise() -> None:
    """The clause before ``valid_from`` keeps its own fields."""
    stored = _RECAPITO.parameters.accrual_rule
    assert stored is not None
    earlier = stored.model_copy(update={"fourteenth": None, "min_days": 14})
    later = stored.model_copy(
        update={"valid_from": date(2025, 1, 1), "previous": earlier}
    )
    params = _RECAPITO.parameters.model_copy(update={"accrual_rule": later})
    rule = month_accrual_rule(_RECAPITO.model_copy(update={"parameters": params}))
    assert rule.valid_from == date(2025, 1, 1)
    assert rule.previous == MonthAccrualRule(
        min_days=14,
        source=f"{_NAME}: Art. 40 c. 2",
        comparison=AccrualComparison.MORE_THAN,
        working_days=True,
        rule=_ID,
        provenance=stored.provenance,
    )


def test_without_a_clause_the_default_applies_as_missing() -> None:
    """The engine default, with a ``missing`` provenance and the CCNL id."""
    params = _RECAPITO.parameters.model_copy(update={"accrual_rule": None})
    rule = month_accrual_rule(_RECAPITO.model_copy(update={"parameters": params}))
    assert rule == MonthAccrualRule(
        min_days=DEFAULT_MONTH_ACCRUAL_RULE.min_days,
        source=DEFAULT_MONTH_ACCRUAL_RULE.source,
        comparison=DEFAULT_MONTH_ACCRUAL_RULE.comparison,
        rule=_ID,
        provenance=MISSING_ACCRUAL_PROVENANCE,
    )
