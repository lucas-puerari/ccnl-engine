"""The debt of a worker who resigns without working the notice.

Poste Italiane level D with one year of service resigns on Tuesday 10 March
2026: one month of notice from the 16th, to 15 April (31 days).  The
employment ends on 31 March: the 15 days of April are not worked.  On 2,000
a month with 14 payments: 2,000 x 14 / 12 x 15 / 31 = 1,129.03.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.debt.rules import (
    WITHHELD,
    worker_debt_effect,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_period,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    notice_of,
    notice_terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_ACT = date(2026, 3, 10)
_ENDED = date(2026, 3, 31)


def _effect(
    terms: NoticeTerms,
    *,
    withheld: bool | None = True,
    act: date = _ACT,
    ended: date = _ENDED,
) -> EventEffect:
    event = NoticeIndemnityEvent(act, withheld_from_worker=withheld)
    period = present(resignation_period(event, terms))
    return worker_debt_effect(event, terms, {"cause": "resignation"}, period, ended)


def test_a_withheld_debt_is_a_provisional_decision_of_the_days_left() -> None:
    """The ratei are in the monthly pay; the inputs state the measure."""
    effect = _effect(notice_terms_of())

    (decision,) = effect.decisions
    assert (decision.reason_code, decision.status, decision.amount) == (
        WITHHELD,
        CalculationStatus.PROVISIONAL,
        Decimal("1129.03"),
    )
    assert (decision.rule, decision.rule_version) == ("test-rule", "2026")
    assert decision.inputs == {
        "cause": "resignation",
        "unworked_days": "15",
        "indemnity_months": Decimal(1),
        "monthly_pay": Decimal(28000) / 12,
        "owed_by_worker": Decimal("1129.03"),
    }
    assert effect.issues == []
    assert effect.items == []


def test_a_ccnl_may_leave_the_ratei_out_of_the_debt() -> None:
    """2,000 x 15 / 31 = 967.74."""
    rules = notice_of("poste-italiane-k700").model_copy(
        update={"worker_debt_without_ratei": True}
    )

    (decision,) = _effect(notice_terms_of(rules=rules)).decisions

    assert decision.amount == Decimal("967.74")
    assert decision.inputs["monthly_pay"] == Decimal(2000)


@pytest.mark.parametrize(
    ("ended", "reason", "amount"),
    [
        # The last day of the notice and one before it: 1 day of 31 left is
        # 2,333.333 / 31 = 75.27.
        (date(2026, 4, 15), "notice_worked", Decimal(0)),
        (date(2026, 4, 14), WITHHELD, Decimal("75.27")),
    ],
)
def test_only_the_days_after_the_end_are_owed(
    ended: date, reason: str, amount: Decimal
) -> None:
    """A notice worked in full is a nil final decision."""
    (decision,) = _effect(notice_terms_of(), ended=ended).decisions

    assert (decision.reason_code, decision.amount) == (reason, amount)


def test_a_debt_the_employer_waives_is_a_nil_final_decision() -> None:
    """Not withheld: the decision still records what was owed."""
    (decision,) = _effect(notice_terms_of(), withheld=False).decisions

    assert (decision.reason_code, decision.status, decision.amount) == (
        "notice_not_withheld",
        CalculationStatus.FINAL,
        Decimal(0),
    )
    assert decision.inputs["owed_by_worker"] == Decimal("1129.03")


def test_an_unstated_withholding_leaves_the_indemnity_out() -> None:
    """The issue names the field, the amount and the days."""
    effect = _effect(notice_terms_of(), withheld=None)

    assert effect.decisions == []
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.fact, issue.blocks) == (
        "notice_owed_by_worker",
        CalculationStatus.INCOMPLETE,
        "withheld_from_worker",
        True,
    )
    assert "owes 1129.03 for 15 unworked days" in issue.message


def test_days_that_may_suspend_the_notice_are_named_with_their_debt() -> None:
    """Five open days of March move the last day to 20 April.

    20 days are then left: 2,333.333 x 20 / 31 = 1,505.38.
    """
    terms = notice_terms_of(open_absences=((date(2026, 3, 20), date(2026, 3, 24)),))

    effect = _effect(terms)

    assert effect.decisions[0].amount == Decimal("1129.03")
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.cause, issue.blocks) == (
        "notice_resignation_suspension_reading",
        CalculationStatus.PROVISIONAL,
        IssueCause.RULE,
        False,
    )
    assert "would owe 1505.38 for 20 unworked days" in issue.message
    assert "1129.03 for 15 days" in issue.message


def test_open_days_outside_the_notice_are_not_named() -> None:
    """An absence before the notice leaves the same days unworked."""
    terms = notice_terms_of(open_absences=((date(2026, 3, 2), date(2026, 3, 6)),))

    assert _effect(terms).issues == []


def _domestic(*, housed: bool) -> NoticeTerms:
    rules = notice_of("lavoro-domestico-convivente")
    if housed:
        rules = rules.model_copy(update={"bands": rules.housed_bands})
    return notice_terms_of(
        rules=rules,
        level="BS",
        weekly_hours=Decimal(54),
        monthly=Decimal("1253.19"),
        yearly_payments=Decimal(13),
    )


def test_a_housed_worker_is_told_the_halved_reading() -> None:
    """Over a year, 60 days whole: 2 x 1253.19 x 13 / 12 = 2715.25.

    Halved to 30 days, one monthly pay: 1357.62.
    """
    effect = _effect(_domestic(housed=True), ended=_ACT)

    assert effect.decisions[0].amount == Decimal("2715.25")
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.cause, issue.blocks) == (
        "notice_housed_resignation_reading",
        CalculationStatus.PROVISIONAL,
        IssueCause.RULE,
        False,
    )
    assert issue.message.startswith("2715.25 is withheld")
    assert issue.message.endswith("the worker would owe 1357.62")


def test_a_worker_without_a_dwelling_has_one_reading() -> None:
    """The other bands are halved by the CCNL itself."""
    assert _effect(_domestic(housed=False), ended=_ACT).issues == []


def _hourly_terms(pattern: WorkPattern | None) -> NoticeTerms:
    """Two calendar weeks counted in scheduled hours, from the day after.

    Returns:
        The terms, a month of 168 hours.
    """
    band = NoticeBand(
        levels=("D",),
        causes=(TerminationCause.RESIGNATION,),
        days=14,
        scheduled_hours=True,
    )
    rules = notice_of("poste-italiane-k700").model_copy(
        update={"bands": (band,), "starts": "day_after"}
    )
    return notice_terms_of(rules=rules, work_pattern=pattern, month_hours=Decimal(168))


def test_a_notice_in_hours_owes_the_hours_left() -> None:
    """11 to 24 March holds 10 working days, 80 hours; after the 17th, 40.

    80 / 168 monthly pays, half of them left:
    2,333.333 x 80 / 168 x 40 / 80 = 555.56, for 7 calendar days.
    """
    pattern = WorkPattern(weekday_hours=(Decimal(8),) * 5 + (Decimal(0),) * 2)

    (decision,) = _effect(_hourly_terms(pattern), ended=date(2026, 3, 17)).decisions

    assert decision.amount == Decimal("555.56")
    assert decision.inputs["unworked_hours"] == Decimal(40)
    assert decision.inputs["unworked_days"] == "7"


def test_a_notice_in_hours_needs_the_schedule() -> None:
    """Without the hours of each weekday nothing is decided."""
    effect = _effect(_hourly_terms(None))

    assert effect.decisions == []
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == [
        ("notice_work_pattern_unknown", "work_pattern", True)
    ]
