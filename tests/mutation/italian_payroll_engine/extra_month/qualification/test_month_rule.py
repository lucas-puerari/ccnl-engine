"""The month rule built from the stored clause, its earlier clause and its 14th."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.models import (
    DEFAULT_MONTH_ACCRUAL_RULE,
    MonthAccrualRule,
)
from italian_payroll_engine.extra_month.qualification.services import (
    MISSING_ACCRUAL_PROVENANCE,
    accrual_rule_id,
    month_accrual_rule,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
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
        min_days=15,
        source=DEFAULT_MONTH_ACCRUAL_RULE.source,
        comparison=AccrualComparison.AT_LEAST,
        rule=_ID,
        provenance=MISSING_ACCRUAL_PROVENANCE,
    )


def test_category_clause_keeps_earlier_and_fourteenth_rule_identity() -> None:
    """Lavanderie arts. 111 and 120 separate the category and its past ratei.

    A 14-day fraction counts for operai under art. 111, while a fraction
    of 15 days does not count for impiegati under art. 120.
    """
    source = RuleProvenance(status=ProvenanceStatus.ASSUMED, note="clause")
    past = ExtraMonthAccrualRule(
        min_days=14, comparison=AccrualComparison.AT_LEAST, provenance=source
    )
    fourteenth = ExtraMonthAccrualRule(
        min_days=15, comparison=AccrualComparison.MORE_THAN, provenance=source
    )
    current = past.model_copy(
        update={
            "valid_from": date(2026, 7, 1),
            "previous": past,
            "fourteenth": fourteenth,
            "fourteenth_after_probation": True,
        }
    )
    params = _RECAPITO.parameters.model_copy(
        update={"accrual_rule_by_category": {WorkerCategory.OPERAIO: current}}
    )
    ccnl = _RECAPITO.model_copy(update={"parameters": params})
    identity = f"{_ID}_by_category[operaio]"
    earlier = MonthAccrualRule(
        min_days=14,
        source=f"{_NAME}: accrual clause",
        rule=identity,
        provenance=source,
    )
    separate = MonthAccrualRule(
        min_days=15,
        source=f"{_NAME}: accrual clause",
        comparison=AccrualComparison.MORE_THAN,
        rule=identity,
        provenance=source,
    )
    assert month_accrual_rule(ccnl, WorkerCategory.OPERAIO) == MonthAccrualRule(
        min_days=14,
        source=f"{_NAME}: accrual clause",
        rule=identity,
        provenance=source,
        valid_from=date(2026, 7, 1),
        previous=earlier,
        fourteenth=separate,
        fourteenth_after_probation=True,
    )


def test_ruleset_identity_survives_the_clause() -> None:
    """A 15-day default fraction uses the signed ruleset's identifier."""
    assert _RECAPITO.ruleset is not None
    ruleset = _RECAPITO.ruleset.model_copy(update={"id": "signed/ratei"})
    ccnl = _RECAPITO.model_copy(update={"ruleset": ruleset})
    assert accrual_rule_id(ccnl) == "signed/ratei:parameters.accrual_rule"
