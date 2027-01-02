"""Former service not stated, counted as none when the CCNL rule says so."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.handlers import _handle_notice_indemnity
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.service.qualification.rules import (
    assumed_service_issues,
)
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
    notice_of,
    notice_terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_ACT = date(2026, 3, 10)
_CODE = "notice_former_service_assumed_none"


def _terms(*, assumed: bool = True, **changes: object) -> NoticeTerms:
    rules = notice_of("poste-italiane-k700").model_copy(
        update={
            "prior_operaio_shares": {"impiegato": Decimal("0.5")},
            "former_service_assumed_none": assumed,
        }
    )
    return notice_terms_of(**{
        "rules": rules,
        "category": WorkerCategory.IMPIEGATO,
        **changes,
    })


def _effect(terms: NoticeTerms) -> EventEffect:
    return _handle_notice_indemnity(NoticeIndemnityEvent(_ACT), handler_context(terms))


def test_the_notice_leaves_the_payslip_payable() -> None:
    """A provisional notice of the seniority fact."""
    (issue,) = assumed_service_issues(_terms())

    assert issue.code == _CODE
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "seniority"
    assert issue.capability == "termination_notice"
    assert not issue.blocks
    assert issue.message == (
        "the notice credits part of the former operaio service and none is "
        "stated: the whole service counts as served in the present category; "
        "state SeniorityFact.operaio_months otherwise"
    )


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"rules": None}, id="no-rules"),
        pytest.param({"assumed": False}, id="not-assumed"),
        pytest.param({"category": WorkerCategory.OPERAIO}, id="no-share"),
        pytest.param(
            {
                "seniority": SeniorityFact(
                    14, _ACT, SenioritySource.EMPLOYER_RECORDS, operaio_months=0
                )
            },
            id="stated",
        ),
    ],
)
def test_nothing_to_say(changes: dict[str, object]) -> None:
    """Without the rule, the reading, the share, or with the months stated."""
    assert assumed_service_issues(_terms(**changes)) == []  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_both_sides_of_the_notice_are_settled(cause: TerminationCause) -> None:
    """The indemnity is that of the whole service, with the notice."""
    effect = _effect(_terms(ended_by=cause))
    stated = _effect(
        _terms(
            ended_by=cause,
            seniority=SeniorityFact(
                14, _ACT, SenioritySource.EMPLOYER_RECORDS, operaio_months=0
            ),
        )
    )

    assert effect.items == stated.items
    assert effect.decisions == stated.decisions
    assert effect.issues[:-1] == stated.issues
    assert effect.issues[-1].code == _CODE
    assert bool(effect.items) is (cause is TerminationCause.DISMISSAL)


def test_a_dismissal_for_just_cause_has_nothing_to_say() -> None:
    """No notice is owed whatever the service."""
    effect = _effect(_terms(ended_by=TerminationCause.DISMISSAL, just_cause=True))

    assert effect.items == []
    assert _CODE not in [i.code for i in effect.issues]


def test_without_the_reading_the_indemnity_stops() -> None:
    """Lapidei and footwear: the months are asked."""
    (issue,) = _effect(_terms(assumed=False)).issues

    assert issue.code == "notice_former_service_unknown"
    assert issue.blocks


def test_an_apprentice_has_one_level_of_notice() -> None:
    """The first level of Gomma plastica or the present one of Legno."""
    rules = notice_of("gomma-plastica-federazione-gomma-plastica")
    assert rules.apprentice_resignation_initial_level

    with pytest.raises(ValidationError, match="the first or the current level"):
        type(rules).model_validate({
            **rules.model_dump(),
            "apprentice_current_level": True,
        })


def test_the_bands_named_for_a_category() -> None:
    """Legno: AS3 has the operai alone, AC1 names no category."""
    rules = notice_of("legno-arredamento-federlegno")

    assert rules.names("AS3", WorkerCategory.OPERAIO)
    assert rules.names("AS3", None)
    assert not rules.names("AS3", WorkerCategory.IMPIEGATO)
    assert rules.names("AC1", WorkerCategory.IMPIEGATO)
    assert not rules.names("AC9", None)
