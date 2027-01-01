"""Extra-month ratei counted with the CCNL accrual rule, or the default.

Hired on 16 June 2026, June has 15 employed days (16 to 30).  Under the
engine default (at least 15 days) June counts and the tredicesima accrues
7 months (June to December); under "more than 15 days" June does not count
and it accrues 6.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.compensation.models import (
    AccrualComparison,
)
from italian_payroll_engine.extra_month.qualification.services import (
    MISSING_ACCRUAL_PROVENANCE,
    month_accrual_rule,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
_SLUG = "commercio-confcommercio"
_SOURCE = RuleProvenance(
    status=ProvenanceStatus.DERIVED,
    location=SourceLocation(
        source_document=SourceDocument(
            document_id="ccnl-test", title="CCNL test", kind=SourceKind.ASSOCIAZIONE
        ),
        section="Art. 1, Tredicesima mensilità",
    ),
)
_MORE_THAN = ExtraMonthAccrualRule(
    min_days=15, comparison=AccrualComparison.MORE_THAN, provenance=_SOURCE
)


def _with_rule(rule: ExtraMonthAccrualRule | None) -> CCNL:
    ccnl = load_ccnl(_SLUG)
    params = ccnl.parameters.model_copy(update={"accrual_rule": rule})
    return ccnl.model_copy(update={"parameters": params})


def test_ccnl_without_the_clause_uses_the_default_as_missing() -> None:
    """No clause: at least 15 days, rule id of the CCNL, provenance missing."""
    rule = month_accrual_rule(_with_rule(None))
    assert (rule.min_days, rule.comparison) == (15, AccrualComparison.AT_LEAST)
    assert rule.rule == "ccnl/commercio-confcommercio:parameters.accrual_rule"
    assert rule.provenance is MISSING_ACCRUAL_PROVENANCE


def test_ccnl_clause_sets_threshold_and_source() -> None:
    """A stored clause gives the threshold, comparison and its record."""
    rule = month_accrual_rule(_with_rule(_MORE_THAN))
    assert (rule.min_days, rule.comparison) == (15, AccrualComparison.MORE_THAN)
    assert rule.provenance is _SOURCE
    assert "Tredicesima" in rule.source
