"""The notice of an intermittent worker, FISM Allegato 4 art. 13.

Ten per cent of the hours of the last year, paid by the hour: 2,000 a month
on 13 payments over a month of 168 hours.  800 hours give 80 hours of notice,
2,000 x 13 / 12 / 168 x 80 = 1,031.75.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.intermittent.rules import (
    intermittent_notice,
)
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
    notice_of,
    notice_terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D = TerminationCause.DISMISSAL
_R = TerminationCause.RESIGNATION
_ROLES = frozenset({"lavoro_intermittente"})


def _effect(
    cause: TerminationCause,
    just_cause: bool | None = False,
    *,
    hours: str | None = "800",
    rules: NoticeRules | None = None,
    roles: frozenset[str] | None = _ROLES,
) -> EventEffect | None:
    terms = notice_terms_of(
        rules=rules or notice_of("scuole-materne-fism"),
        roles=roles,
        yearly_payments=Decimal(13),
        month_hours=Decimal(168),
    )
    event = NoticeIndemnityEvent(
        date(2026, 3, 10),
        hours_worked_last_year=None if hours is None else Decimal(hours),
    )
    return intermittent_notice(
        event,
        terms,
        (cause, just_cause),
        {"cause": cause.value},
        handler_context(terms),
    )


def test_a_dismissal_pays_a_tenth_of_the_hours_of_the_year() -> None:
    """The decision states the hours and the hourly pay."""
    effect = _effect(_D)

    assert effect is not None
    (decision,) = effect.decisions
    assert (decision.reason_code, decision.amount) == (
        "notice_indemnity_due",
        Decimal("1031.75"),
    )
    assert decision.inputs == {
        "cause": "dismissal",
        "hours_worked_last_year": Decimal(800),
        "notice_hours": Decimal("80.00"),
        "hourly_pay": Decimal(26000) / 12 / 168,
    }
    assert effect.tfr_delta == Decimal(0)


def test_a_ccnl_may_put_the_indemnity_in_the_tfr() -> None:
    """``tfr_base`` true: the whole amount accrues."""
    rules = notice_of("scuole-materne-fism").model_copy(update={"tfr_base": True})

    effect = _effect(_D, rules=rules)

    assert effect is not None
    assert effect.tfr_delta == Decimal("1031.75")


def test_the_hours_of_the_last_year_are_asked() -> None:
    """The notice is a share of them."""
    effect = _effect(_D, hours=None)

    assert effect is not None
    assert effect.items == []
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == [
        ("notice_intermittent_hours_unknown", "hours_worked_last_year", True)
    ]


@pytest.mark.parametrize(
    ("cause", "just_cause"),
    [(_D, True), (TerminationCause.MUTUAL_AGREEMENT, None)],
    ids=["dismissal_for_just_cause", "agreement"],
)
def test_an_end_that_owes_no_notice_is_nil(
    cause: TerminationCause, just_cause: bool | None
) -> None:
    """Nobody owes a notice."""
    effect = _effect(cause, just_cause)

    assert effect is not None
    assert [(d.reason_code, d.amount) for d in effect.decisions] == [
        ("notice_not_owed", Decimal(0))
    ]


@pytest.mark.parametrize(
    ("cause", "just_cause"),
    [(_R, False), (_R, True), (TerminationCause.DEATH, None)],
    ids=["resignation", "resignation_for_just_cause", "death"],
)
def test_the_clause_measures_a_dismissal_only(
    cause: TerminationCause, just_cause: bool | None
) -> None:
    """Another end where a notice is owed is not computed."""
    effect = _effect(cause, just_cause)

    assert effect is not None
    (issue,) = effect.issues
    assert (issue.code, issue.blocks) == ("notice_intermittent_not_measured", True)
    assert f"that of a {cause.value} is not computed" in issue.message


def test_a_worker_of_another_role_is_not_read_by_the_clause() -> None:
    """The caller goes on with the ordinary notice."""
    assert _effect(_D, roles=None) is None
