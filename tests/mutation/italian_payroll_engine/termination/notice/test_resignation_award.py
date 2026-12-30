"""Direct tests of the retirement alternative and service threshold."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.resignation.handlers import (
    add_resignation_award,
    resignation_terms,
)
from italian_payroll_engine.termination.notice.services import NoticeTerms


def test_just_cause_service_and_retirement_routing() -> None:
    """The exact anniversary takes four months and the next day six."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    award = work.notice.just_cause_resignation
    assert award is not None
    hire = date(2016, 3, 10)
    ended = date(2026, 3, 10)
    assert award.months(hire, ended) == 4
    assert award.months(hire, date(2026, 3, 11)) == 6
    cause = TerminationCause.RESIGNATION
    terms = NoticeTerms(
        rules=work.notice,
        level="3A1",
        seniority=None,
        ended_on=ended,
        ended_by=cause,
        just_cause=True,
        permanent=True,
        monthly=Decimal(0),
        yearly_payments=Decimal(13),
        rule="notice",
        rule_version="1",
    )
    voluntary = NoticeIndemnityEvent(ended, retirement_conditions_met=False)
    routed = resignation_terms(voluntary, terms, cause)
    assert not isinstance(routed, EventEffect)
    assert routed[0].ground is DismissalGround.JUSTIFIED_REASON
    assert routed[1] is award
    assert resignation_terms(voluntary, terms, TerminationCause.DISMISSAL) == (
        terms,
        None,
    )
    retirement = NoticeIndemnityEvent(ended, retirement_conditions_met=True)
    routed = resignation_terms(retirement, terms, cause)
    assert not isinstance(routed, EventEffect)
    assert routed[0].ground is DismissalGround.RETIREMENT
    assert routed[1] is None
    missing = resignation_terms(NoticeIndemnityEvent(ended), terms, cause)
    assert isinstance(missing, EventEffect)
    assert missing.issues[0].fact == "retirement_conditions_met"
    effect = EventEffect()
    add_resignation_award(effect, award, terms, ended, cast("_EventHandlerCtx", None))
    assert effect.issues[0].code == "resignation_actual_service_unknown"
