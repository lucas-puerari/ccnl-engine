"""Who owes the notice of a termination, and what the handler books for it.

Poste Italiane level D, one year of service, 2,000 a month on 14 payments
(2,333.333 with the ratei).  A dismissal received on Tuesday 10 March 2026
opens two months from the 16th, to 15 May (61 days); the employment ends on
31 March, so 45 days are not worked: 2,333.333 x 2 x 45 / 61 = 3,442.62.
The CCNL leaves the indemnity out of the TFR base.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.handlers import (
    _handle_notice_indemnity,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
    hourly_rules,
    notice_of,
    notice_terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_ACT = date(2026, 3, 10)
_D = TerminationCause.DISMISSAL
_R = TerminationCause.RESIGNATION
_DEATH = TerminationCause.DEATH


def _handled(
    terms: NoticeTerms,
    event: NoticeIndemnityEvent | None = None,
) -> EventEffect:
    ended = terms.ended_on or _ACT
    return _handle_notice_indemnity(
        event or NoticeIndemnityEvent(_ACT),
        handler_context(terms, ended.replace(day=27)),
    )


def _dismissed(**changes: object) -> NoticeTerms:
    return notice_terms_of(ended_by=_D, **changes)


def test_a_dismissal_pays_the_days_not_worked() -> None:
    """One item in the INPS base, out of the TFR, with the notice it is of."""
    effect = _handled(_dismissed())

    (item,) = effect.items
    (decision,) = effect.decisions
    amount = Decimal("3442.62")
    assert (item.item_id, item.amount, decision.reason_code) == (
        "notice-1",
        amount,
        "notice_indemnity_due",
    )
    assert (effect.inps_delta, effect.apart_inps_delta, effect.tfr_delta) == (
        amount,
        amount,
        Decimal(0),
    )
    assert decision.inputs == {
        "cause": "dismissal",
        "just_cause": "false",
        "received_on": "2026-03-10",
        "ended_on": "2026-03-31",
        "months_of_service": "14",
        "notice_first_day": "2026-03-16",
        "notice_last_day": "2026-05-15",
        "notice_days": "61",
        "unworked_days": "45",
        "indemnity_months": Decimal(2),
        "monthly_pay": Decimal(28000) / 12,
    }
    assert effect.issues == []


def test_a_notice_worked_to_its_last_day_pays_nothing() -> None:
    """The employment ends on 15 May: a nil final decision."""
    effect = _handled(_dismissed(ended_on=date(2026, 5, 15)))

    assert effect.items == []
    assert [(d.reason_code, d.amount) for d in effect.decisions] == [
        ("notice_worked", Decimal(0))
    ]


def test_a_band_that_puts_the_indemnity_in_the_tfr_adds_it() -> None:
    """``tfr_base`` of the CCNL: the whole amount accrues."""
    rules = notice_of("poste-italiane-k700").model_copy(update={"tfr_base": True})

    effect = _handled(_dismissed(rules=rules))

    assert effect.tfr_delta == Decimal("3442.62")


def test_a_dismissal_in_scheduled_hours_pays_the_hours_left() -> None:
    """11 to 24 March, 80 hours; after the 17th 40 of them are left.

    2,333.333 x 80 / 168 x 40 / 80 = 555.56.
    """
    pattern = WorkPattern(weekday_hours=(Decimal(8),) * 5 + (Decimal(0),) * 2)
    terms = _dismissed(
        rules=hourly_rules(_D),
        work_pattern=pattern,
        month_hours=Decimal(168),
        ended_on=date(2026, 3, 17),
    )

    (decision,) = _handled(terms).decisions

    assert decision.amount == Decimal("555.56")
    assert decision.inputs["unworked_hours"] == Decimal(40)


def test_a_dismissal_in_scheduled_hours_needs_the_schedule() -> None:
    """The issue names the work pattern and nothing is paid."""
    terms = _dismissed(rules=hourly_rules(_D), month_hours=Decimal(168))

    effect = _handled(terms)

    assert effect.items == []
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == [
        ("notice_work_pattern_unknown", "work_pattern", True)
    ]


def test_a_dismissal_without_the_service_is_not_priced() -> None:
    """The band depends on the seniority, which the issue names."""
    effect = _handled(_dismissed(seniority=None))

    assert effect.decisions == []
    assert [(i.fact, i.blocks) for i in effect.issues] == [("seniority", True)]


def test_a_cause_not_stated_is_asked() -> None:
    """Neither party can be named."""
    effect = _handled(notice_terms_of(ended_by=None))

    assert effect.decisions == []
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == [
        ("notice_cause_unknown", "ended_by", True)
    ]


def test_an_act_within_the_probation_owes_nothing() -> None:
    """The last day of the probation is in it (art. 2096 c.c.)."""
    effect = _handled(_dismissed(probation_until=_ACT))

    assert [(d.reason_code, d.amount) for d in effect.decisions] == [
        ("notice_not_owed_in_probation", Decimal(0))
    ]
    assert effect.items == []


def test_a_resignation_is_the_debt_of_the_worker() -> None:
    """One month to 15 April, 15 days left: 1,129.03 withheld."""
    event = NoticeIndemnityEvent(_ACT, withheld_from_worker=True)

    effect = _handled(notice_terms_of(), event)

    assert [(d.reason_code, d.amount) for d in effect.decisions] == [
        ("notice_withheld_from_worker", Decimal("1129.03"))
    ]
    assert effect.items == []


def test_a_resignation_without_a_ccnl_notice_says_so() -> None:
    """The debt cannot be measured."""
    effect = _handled(notice_terms_of(rules=None))

    assert effect.decisions == []
    assert [(i.code, i.blocks) for i in effect.issues] == [
        ("notice_rule_missing", True)
    ]


def test_a_fixed_term_with_its_own_end_clause_is_settled_by_it() -> None:
    """Turismo: the 1.5 months left of 1,200 are the indemnity, 1,800."""
    terms = _dismissed(
        rules=notice_of("turismo-federalberghi"),
        level="4",
        permanent=False,
        fixed_term=FixedTerm(term_ends_on=date(2026, 9, 30)),
        ended_on=date(2026, 8, 15),
        monthly=Decimal(1200),
        yearly_payments=Decimal(12),
    )

    (decision,) = _handled(terms, NoticeIndemnityEvent(date(2026, 8, 15))).decisions

    assert (decision.reason_code, decision.amount) == (
        "fixed_term_end_indemnity_due",
        Decimal("1800.00"),
    )


def _justified(**changes: object) -> NoticeTerms:
    hired = date(2020, 1, 1)
    return notice_terms_of(
        rules=notice_of("bancari-abi"),
        level="QD1",
        roles=frozenset(),
        just_cause=True,
        hired_on=hired,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        **changes,
    )


def test_a_resignation_for_just_cause_adds_the_award_of_the_ccnl() -> None:
    """ABI art. 88 c. 3: four months up to ten years, 4 x 2,000 = 8,000.

    The run says that it supposes no right to a pension.
    """
    effect = _handled(_justified())

    award = [d for d in effect.decisions if d.reason_code.startswith("resignation")]
    assert [(d.reason_code, d.amount) for d in award] == [
        ("resignation_indemnity_due", Decimal("8000.00"))
    ]
    assert ("resignation_retirement_conditions_unknown", False) in [
        (i.code, i.blocks) for i in effect.issues
    ]


def test_a_worker_who_retires_gets_no_award() -> None:
    """The retirement conditions are stated: nothing is supposed."""
    event = NoticeIndemnityEvent(_ACT, retirement_conditions_met=True)

    effect = _handled(_justified(ground=DismissalGround.RETIREMENT), event)

    assert not [d for d in effect.decisions if d.reason_code.startswith("resignation")]
    assert "resignation_retirement_conditions_unknown" not in [
        i.code for i in effect.issues
    ]


def _died(hired: date, survivor: bool | None) -> EventEffect:
    terms = notice_terms_of(
        rules=notice_of("tessile-smi"),
        level="4",
        ended_by=_DEATH,
        just_cause=None,
        ended_on=_ACT,
        hired_on=hired,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        eligible_death_survivor=survivor,
    )
    return _handled(terms)


@pytest.mark.parametrize(
    ("hired", "survivor", "asked"),
    [
        (date(2025, 1, 1), None, True),
        # One day short of five years, and five years on the day of death.
        (date(2021, 3, 11), None, True),
        (date(2021, 3, 10), None, False),
        (date(2025, 1, 1), False, False),
    ],
)
def test_an_unknown_survivor_is_named_below_the_minimum_service(
    hired: date, survivor: bool | None, asked: bool
) -> None:
    """Tessile pays a survivor five years of service at least."""
    codes = [i.code for i in _died(hired, survivor).issues]

    assert ("death_survivor_eligibility_unknown" in codes) is asked


def test_a_resignation_of_a_level_without_a_band_computes_no_debt() -> None:
    """ANAS level C has no resignation band: the debt is left uncomputed."""
    terms = notice_terms_of(rules=notice_of("anas"), level="C")

    effect = _handle_notice_indemnity(
        NoticeIndemnityEvent(date(2026, 3, 31)), handler_context(terms)
    )

    assert (effect.items, effect.decisions) == ([], [])
    assert [(i.code, i.status) for i in effect.issues] == [
        ("notice_band_missing", CalculationStatus.INCOMPLETE)
    ]
