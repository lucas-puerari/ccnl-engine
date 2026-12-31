"""The notice of the employer doubled after the building changes owner.

Portieri art. 143 c. 4, with the 12 months of art. 133 left as they are.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import DismissalGround
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.ownership.models import OwnershipDoubling
from italian_payroll_engine.termination.notice.ownership.rules import (
    after_ownership_change,
)
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_CHANGED = date(2025, 6, 15)
_PLAIN = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_RULE = OwnershipDoubling(
    levels=("A2",),
    within_months=12,
    except_grounds=(DismissalGround.CLOSURE,),
    provenance=_PLAIN,
)


def _rules(rule: OwnershipDoubling | None = _RULE) -> NoticeRules:
    work = load_ccnl("portieri-fabbricati-confedilizia").work_rules
    assert work is not None
    assert work.notice is not None
    return work.notice.model_copy(update={"ownership_doubling": rule})


def _band(*grounds: DismissalGround) -> NoticeBand:
    return NoticeBand(
        levels=("A2",),
        causes=("dismissal",),  # type: ignore[arg-type]
        grounds=grounds,
        months=3,
        days=5,
    )


@pytest.mark.parametrize(
    ("received", "months", "days"),
    [
        (_CHANGED, 6, 10),
        (date(2026, 6, 15), 6, 10),
        (date(2026, 6, 16), 3, 5),
    ],
)
def test_within_a_year_the_notice_doubles(
    received: date, months: int, days: int
) -> None:
    """The last day of the year is within it."""
    event = NoticeIndemnityEvent(received, ownership_changed_on=_CHANGED)
    found = after_ownership_change(_band(), event, _terms(rules=_rules(), level="A2"))
    assert (found.months, found.days) == (months, days)


@pytest.mark.parametrize(
    ("changed", "terms", "grounds"),
    [
        (None, {"rules": _rules(), "level": "A2"}, ()),
        (_CHANGED, {"rules": None, "level": "A2"}, ()),
        (_CHANGED, {"rules": _rules(None), "level": "A2"}, ()),
        (_CHANGED, {"rules": _rules(), "level": "A1"}, ()),
        (_CHANGED, {"rules": _rules(), "level": "A2"}, (DismissalGround.CLOSURE,)),
    ],
    ids=["no-change", "no-rules", "no-clause", "level", "elimination"],
)
def test_any_other_notice_is_the_plain_one(
    changed: date | None, terms: dict[str, object], grounds: tuple[DismissalGround, ...]
) -> None:
    """The band comes back as it is."""
    band = _band(*grounds)
    event = NoticeIndemnityEvent(date(2025, 7, 1), ownership_changed_on=changed)
    assert after_ownership_change(band, event, _terms(**terms)) is band


def test_another_ground_doubles_too() -> None:
    """Only the grounds of the clause keep their own notice."""
    event = NoticeIndemnityEvent(date(2025, 7, 1), ownership_changed_on=_CHANGED)
    found = after_ownership_change(
        _band(DismissalGround.RETIREMENT), event, _terms(rules=_rules(), level="A2")
    )
    assert found.months == 6


@pytest.mark.parametrize("wrong", [{"levels": ()}, {"within_months": 0}])
def test_a_clause_without_reach_is_refused(wrong: dict[str, object]) -> None:
    """It names a level and a month at least."""
    with pytest.raises(ValidationError):
        OwnershipDoubling.model_validate({**_RULE.model_dump(), **wrong})
    assert (
        OwnershipDoubling.model_validate({
            **_RULE.model_dump(),
            "within_months": 1,
        }).within_months
        == 1
    )
