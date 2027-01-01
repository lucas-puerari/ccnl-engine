"""Issues for unassigned garnishments and outstanding advances."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.decision.models import IssueCause
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.personal_withholding.issue.services import (
    residual_issue,
    unassigned_issue,
)


def test_unassigned_garnishments_report_a_missing_fact() -> None:
    """Two ordinary garnishments without assigned installments lack a fact."""
    first = PersonalWithholding(
        "first",
        PersonalWithholdingKind.ORDINARY,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(100),
    )
    second = PersonalWithholding(
        "second",
        PersonalWithholdingKind.ORDINARY,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(100),
    )
    issue = unassigned_issue([first, second])
    assert issue is not None
    assert issue.cause is IssueCause.FACT


def test_unstated_advance_names_the_missing_fact() -> None:
    """An advance's whole-at-end agreement must be stated when unknown."""
    advance = PersonalWithholding(
        "advance",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(100),
        Decimal(10),
    )
    issue = residual_issue(advance, Decimal(90), Decimal(0))
    assert issue.fact == "whole_at_end"
