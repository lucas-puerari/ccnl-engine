"""The issue of seniority increments that differ by an unknown category."""

from __future__ import annotations

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.category.rules import CATEGORY_FACT
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.seniority.category.rules import (
    SENIORITY_CATEGORY_UNKNOWN,
    increments_category_issue,
)

_LOCATION = SourceLocation(
    source_document=SourceDocument(
        document_id="ccnl-categoria", title="CCNL categoria", kind=SourceKind.CNEL
    ),
    section="art. 1",
)


def test_the_issue_names_the_capability_and_the_source() -> None:
    """The issue is about seniority, cites the given source and asks the category."""
    issue = increments_category_issue("seniority", _LOCATION)

    assert issue.code == SENIORITY_CATEGORY_UNKNOWN
    assert issue.capability == "seniority"
    assert issue.source is _LOCATION
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == CATEGORY_FACT


def test_the_issue_without_a_source_has_none() -> None:
    """The message says why the category matters; no cited article, no source."""
    issue = increments_category_issue("seniority", None)

    assert issue.source is None
    assert issue.capability == "seniority"
    assert issue.message.startswith(
        "the CCNL sets the seniority increments of the level by the "
        "category of the worker,"
    )
