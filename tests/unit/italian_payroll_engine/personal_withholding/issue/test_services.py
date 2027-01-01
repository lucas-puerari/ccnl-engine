"""Issues for unassigned garnishments and outstanding advances."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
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
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "installment"
    assert issue.cause is IssueCause.FACT
    assert issue.capability == "personal_withholdings"
    assert issue.message == (
        "personal_withholdings: state the installment the ordinanza "
        "di assegnazione sets for each garnishment of one kind (art. 553 c.p.c.)"
    )


@pytest.mark.parametrize(
    ("whole_at_end", "fact", "cause", "guidance"),
    [
        pytest.param(
            None,
            "whole_at_end",
            IssueCause.FACT,
            "state PersonalWithholding.whole_at_end True if the CCNL or the "
            "agreement makes the whole of it due at the end (Turismo art. 172 c. 4)",
            id="unstated",
        ),
        pytest.param(
            False, None, IssueCause.RULE, "recover it outside the payroll", id="stated"
        ),
    ],
)
def test_advance_residual_names_the_agreement_only_when_unstated(
    whole_at_end: bool | None, fact: str | None, cause: IssueCause, guidance: str
) -> None:
    """An unpaid advance is provisional whether or not its terms are known."""
    advance = PersonalWithholding(
        "loan",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(100),
        Decimal(10),
        whole_at_end=whole_at_end,
    )
    residual = Decimal(100) - Decimal(10)
    issue = residual_issue(advance, residual, Decimal(0))
    assert issue.fact == fact
    assert issue.cause is cause
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == "personal_withholdings"
    assert issue.message == (
        "90 of the advance loan is not recovered at the end of the employment: "
        f"{guidance}"
    )


def test_creditor_residual_reports_tfr_and_provisional_status() -> None:
    """The unpaid creditor is told the net TFR settled outside withholding."""
    creditor = PersonalWithholding(
        "creditor",
        PersonalWithholdingKind.ORDINARY,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(100),
    )
    # The issue receives the original 100 less the 10 already withheld.
    issue = residual_issue(creditor, Decimal(100) - Decimal(10), Decimal(42))
    assert "90 of the ordinary creditor is still due" in issue.message
    assert "settles 42 of TFR net" in issue.message
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == "personal_withholdings"
