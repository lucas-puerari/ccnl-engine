"""Directly pin each missing or inconsistent fixed-term notice date."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.handlers import _not_owed
from italian_payroll_engine.termination.notice.selection import _unstated
from italian_payroll_engine.termination.notice.worker import resignation_period
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import _terms


@pytest.mark.parametrize(
    ("start", "end", "code", "fact", "text"),
    [
        (
            None,
            date(2026, 12, 31),
            "notice_contract_start_unknown",
            "hired_on",
            "EmploymentPeriod.hired_on",
        ),
        (
            date(2026, 1, 1),
            None,
            "notice_contract_end_unknown",
            "term_ends_on",
            "FixedTerm.term_ends_on",
        ),
        (
            date(2026, 1, 2),
            date(2026, 1, 1),
            "notice_contract_dates_invalid",
            "term_ends_on",
            "precedes its start",
        ),
    ],
)
def test_fixed_term_date_questions(
    start: date | None, end: date | None, code: str, fact: str, text: str
) -> None:
    """University 2005 art. 30, p. 24: unknown dates never create a debt."""
    ccnl = load_ccnl("universita-aran")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.notice is not None
    assert ccnl.work_rules.notice.fixed_term_contract_notice is not None
    terms = _terms(
        rules=ccnl.work_rules.notice,
        fixed_term=FixedTerm(term_ends_on=end),
        hired_on=start,
    )
    if start is None:
        with pytest.raises(ValueError, match="got 'hired_on'"):
            _unstated(terms)
        return
    result = _unstated(terms)
    assert result is not None
    assert len(result.issues) == 1
    issue = result.issues[0]
    assert (issue.code, issue.fact, issue.status.value, issue.capability) == (
        code,
        fact,
        "incomplete",
        "termination_notice",
    )
    assert text in issue.message


def test_resignation_without_term_date_has_no_period() -> None:
    """University 2005 art. 30, p. 24: unknown term cannot yield EUR 100 debt."""
    univ = load_ccnl("universita-aran")
    poste = load_ccnl("poste-italiane-k700")
    assert univ.work_rules is not None
    assert univ.work_rules.notice is not None
    assert poste.work_rules is not None
    assert poste.work_rules.notice is not None
    ratio = univ.work_rules.notice.fixed_term_contract_notice
    assert ratio is not None
    rules = poste.work_rules.notice.model_copy(
        update={"fixed_term_contract_notice": ratio}
    )
    terms = _terms(rules=rules, fixed_term=FixedTerm(), hired_on=date(2026, 1, 1))
    assert resignation_period(NoticeIndemnityEvent(date(2026, 1, 16)), terms) is None


def test_short_resignation_without_band_owes_no_notice() -> None:
    """University 2005 art. 30, p. 24: 14 days are below the 15-day block."""
    ccnl = load_ccnl("universita-aran")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.notice is not None
    terms = _terms(
        rules=ccnl.work_rules.notice,
        level="not-a-level",
        fixed_term=FixedTerm(term_ends_on=date(2026, 1, 14)),
        hired_on=date(2026, 1, 1),
    )
    effect = _not_owed(TerminationCause.RESIGNATION, terms, {}, None)
    assert effect.issues == []
    assert len(effect.decisions) == 1
    decision = effect.decisions[0]
    assert (decision.reason_code, decision.amount, decision.status.value) == (
        "notice_not_owed",
        Decimal(0),
        "final",
    )
