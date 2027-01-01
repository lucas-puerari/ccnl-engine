"""What an issue or a decision is refused for."""

from __future__ import annotations

import re
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.fact.models import PUBLIC_FACTS
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    DecisionOrigin,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)

if TYPE_CHECKING:
    from collections.abc import Callable

_ISSUE = partial(CalculationIssue, status=CalculationStatus.PROVISIONAL, message="why")
_DECISION = partial(
    CalculationDecision,
    capability="surtax",
    status=CalculationStatus.FINAL,
    reason_code="applied",
    rule="rule",
    rule_version="2026",
)
_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="d", title="t", kind=SourceKind.LEGGE, url="https://example.org"
    )
)


@pytest.mark.parametrize(
    ("build", "message"),
    [
        (
            partial(_ISSUE, "Bad Code"),
            ("code must be lower snake case (e.g. 'unknown_table'); got 'Bad Code'"),
        ),
        (partial(_ISSUE, "code", message=""), "message must not be empty"),
        (
            partial(_ISSUE, "code", fact="shoe_size"),
            f"fact must be one of {sorted(PUBLIC_FACTS)}; got 'shoe_size'",
        ),
        (
            partial(_ISSUE, "no_cause"),
            (
                "issue 'no_cause' names no fact: its cause must be IssueCause.RULE "
                "or IssueCause.CONDITION"
            ),
        ),
        (partial(_DECISION, capability=""), "capability must not be empty"),
        (
            partial(_DECISION, reason_code="Bad Code"),
            (
                "reason_code must be lower snake case (e.g. 'unknown_table'); "
                "got 'Bad Code'"
            ),
        ),
        (partial(_DECISION, rule=""), "rule must not be empty"),
        (partial(_DECISION, rule_version=""), "rule_version must not be empty"),
        (
            partial(_DECISION, amount=Decimal("NaN")),
            "amount must be finite; got NaN",
        ),
        (
            partial(_DECISION, origin=DecisionOrigin.CALLER_SUPPLIED, source=_SOURCE),
            "a caller-supplied decision cannot cite a source",
        ),
    ],
)
def test_a_record_that_says_too_little_or_too_much_is_refused(
    build: Callable[[], object], message: str
) -> None:
    """The message says what the record must hold."""
    with pytest.raises(ValueError, match=re.escape(message)) as refused:
        build()

    assert str(refused.value) == message


def test_worst_status_uses_severity_not_string_order() -> None:
    """Incomplete is more severe than provisional despite its spelling."""
    assert (
        CalculationStatus.worst([
            CalculationStatus.INCOMPLETE,
            CalculationStatus.PROVISIONAL,
        ])
        is CalculationStatus.INCOMPLETE
    )
