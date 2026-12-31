"""The pay left to the term the worker owes, Turismo arts. 211 and 262 cc. 2-3."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.causes.types import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.termination.notice.debt.services import owed_by_worker
from italian_payroll_engine.termination.notice.fixed_term.debt.rules import (
    early_end_debt,
    fault_notice,
    worker_owes,
)
from italian_payroll_engine.termination.notice.fixed_term.models import FixedTermEnd
from italian_payroll_engine.termination.notice.services import NoticeTerms

_DISMISSED = TerminationCause.DISMISSAL
_RESIGNED = TerminationCause.RESIGNATION
_MISSING = RuleProvenance(status=ProvenanceStatus.MISSING)
_WHERE = SourceLocation(
    source_document=SourceDocument(
        document_id="t",
        title="t",
        kind=SourceKind.ASSOCIAZIONE,
        url="https://example.org/t.pdf",
        sha256="0" * 64,
    ),
    section="Art. 211 c. 2",
)
_CLAUSE = RuleProvenance(status=ProvenanceStatus.DERIVED, location=_WHERE, note="t")
_RULE = FixedTermEnd(provenance=_MISSING, worker_owes=_CLAUSE)
_SILENT = FixedTermEnd(provenance=_MISSING)


def _terms(
    cause: TerminationCause | None = _DISMISSED,
    just_cause: bool | None = True,
    disciplinary: bool | None = None,
    ground: DismissalGround | None = None,
) -> NoticeTerms:
    return NoticeTerms(
        rules=None,
        level="4",
        seniority=None,
        ended_on=date(2026, 8, 15),
        ended_by=cause,
        just_cause=just_cause,
        permanent=False,
        monthly=Decimal(2000),
        yearly_payments=Decimal(14),
        rule="test",
        rule_version="v1",
        ground=ground,
        disciplinary=disciplinary,
    )


@pytest.mark.parametrize(
    ("rule", "cause", "just_cause", "disciplinary", "owes"),
    [
        (_RULE, _RESIGNED, False, None, True),
        (_RULE, _RESIGNED, True, None, False),
        (_RULE, _RESIGNED, None, None, False),
        (_RULE, _DISMISSED, True, True, True),
        (_RULE, _DISMISSED, True, None, False),
        (_RULE, _DISMISSED, True, False, False),
        (_RULE, _DISMISSED, False, True, False),
        (_RULE, _DISMISSED, None, True, False),
        (_RULE, TerminationCause.MUTUAL_AGREEMENT, True, True, False),
        (_SILENT, _RESIGNED, False, None, False),
        (_SILENT, _DISMISSED, True, True, False),
    ],
)
def test_who_owes_the_pay_left(
    rule: FixedTermEnd,
    cause: TerminationCause,
    *,
    just_cause: bool | None,
    disciplinary: bool | None,
    owes: bool,
) -> None:
    """An unjust resignation, or a dismissal stated as the worker's fault."""
    assert worker_owes(rule, cause, just_cause, disciplinary) is owes


def test_a_dismissal_for_just_cause_asks_whose_fault_it_is() -> None:
    """The just cause alone makes no debt: a notice names the fact."""
    issue = fault_notice(_RULE, _terms())
    assert issue is not None
    assert (issue.code, issue.capability, issue.fact, issue.blocks) == (
        "fixed_term_end_fault_unstated",
        "termination_notice",
        "disciplinary_dismissal",
        False,
    )
    assert (issue.status, issue.cause and issue.cause.value) == (
        CalculationStatus.PROVISIONAL,
        "fact",
    )
    assert issue.message == (
        "the CCNL makes a worker dismissed for his own fault before the term owe "
        "the pay left to it: no debt is computed; state "
        "EmploymentPeriod.disciplinary_dismissal"
    )


@pytest.mark.parametrize(
    ("rule", "terms"),
    [
        (_SILENT, _terms()),
        (_RULE, _terms(cause=_RESIGNED)),
        (_RULE, _terms(just_cause=False)),
        (_RULE, _terms(disciplinary=False)),
        (_RULE, _terms(ground=DismissalGround.CLOSURE)),
    ],
    ids=["no-clause", "resignation", "unjust", "not-disciplinary", "ground"],
)
def test_nothing_is_asked_when_the_fault_is_settled(
    rule: FixedTermEnd, terms: NoticeTerms
) -> None:
    """Another end, a stated fact or a stated ground leave no notice."""
    assert fault_notice(rule, terms) is None


def test_the_employer_states_whether_it_withholds_the_debt() -> None:
    """Unstated, an incomplete issue; not withheld, nil; withheld, provisional."""
    amount = Decimal("2967.46")
    given = {"share": Decimal(1)}

    def effect(withheld: bool | None) -> object:
        event = NoticeIndemnityEvent(date(2026, 8, 15), withheld_from_worker=withheld)
        return early_end_debt(event, _terms(_RESIGNED), _RULE, amount, dict(given))

    asked = effect(None)
    (issue,) = asked.issues  # type: ignore[attr-defined]
    assert asked.decisions == []  # type: ignore[attr-defined]
    assert (issue.code, issue.fact, issue.status) == (
        "fixed_term_end_owed_by_worker",
        "withheld_from_worker",
        CalculationStatus.INCOMPLETE,
    )
    assert issue.message == (
        "the worker owes 2967.46, the pay left to the term of the contract; state "
        "NoticeIndemnityEvent.withheld_from_worker"
    )
    for withheld, reason, status, taken in (
        (False, "fixed_term_end_not_withheld", CalculationStatus.FINAL, Decimal(0)),
        (True, "notice_withheld_from_worker", CalculationStatus.PROVISIONAL, amount),
    ):
        (decision,) = effect(withheld).decisions  # type: ignore[attr-defined]
        assert (decision.reason_code, decision.status, decision.amount) == (
            reason,
            status,
            taken,
        )
        assert decision.inputs == {**given, "owed_by_worker": amount}
        assert (decision.rule, decision.rule_version, decision.source) == (
            "test.fixed_term_end.worker_owes",
            "v1",
            _WHERE,
        )
        assert decision.capability == "termination_notice"
        assert owed_by_worker([decision]) == taken
