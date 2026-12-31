"""Prior manual service uses the stated months and the current qualification."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.inputs import WorkerCategory as Category
from italian_payroll_engine.termination.notice.service.qualification import (
    former_share,
    weighted_service,
)
from italian_payroll_engine.termination.notice.services import NoticeTerms

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules


@pytest.fixture
def rules() -> NoticeRules:
    """Use a real provenance and attach the qualification fractions under test."""
    work = load_ccnl("trasporto-aereo-assaeroporti").work_rules
    assert work is not None and work.notice is not None
    return type(work.notice).model_validate({
        **work.notice.model_dump(),
        "prior_operaio_shares": {
            "intermedio": "0.4",
            "impiegato": "0.25",
            "quadro": "0.5",
        },
    })


@pytest.mark.parametrize(
    ("category", "roles", "share"),
    [
        (Category.IMPIEGATO, frozenset({"intermedio"}), "0.4"),
        (Category.IMPIEGATO, None, "0.25"),
        (Category.QUADRO, None, "0.5"),
        (Category.OPERAIO, frozenset(), None),
        (None, frozenset(), None),
    ],
)
def test_role_overrides_category(
    rules: NoticeRules,
    category: Category | None,
    roles: frozenset[str] | None,
    share: str | None,
) -> None:
    """An intermediate can have a different fraction from the legal category."""
    terms = NoticeTerms(
        rules=rules,
        level="1",
        seniority=None,
        ended_on=None,
        ended_by=TerminationCause.DISMISSAL,
        just_cause=False,
        permanent=True,
        monthly=Decimal(1000),
        yearly_payments=Decimal(13),
        rule="notice",
        rule_version="1",
        roles=roles,
        category=category,
    )
    assert former_share(rules, terms) == (None if share is None else Decimal(share))


@pytest.mark.parametrize(
    ("day", "expected"), [(9, (59, True)), (10, (60, False)), (11, (60, True))]
)
def test_weighted_service_preserves_the_day_boundary(
    day: int, expected: tuple[int, bool]
) -> None:
    """On the anniversary: 72 months less three quarters of 16 is exactly 60."""
    fact = SeniorityFact.since(date(2020, 3, 10), SenioritySource.EMPLOYER_RECORDS)
    act = date(2026, 3, day)
    assert (
        weighted_service(
            fact.months_at(act), fact.part_month_on(act), 16, Decimal("0.25")
        )
        == expected
    )


def test_fractional_month_is_not_a_completed_month() -> None:
    """A 40 percent credit of one former month stays a fraction."""
    assert weighted_service(60, False, 1, Decimal("0.4")) == (59, True)


@pytest.mark.parametrize("share", ["0", "1.01"])
def test_validate_share(rules: NoticeRules, share: str) -> None:
    """The credited fraction is positive and cannot exceed the service itself."""
    with pytest.raises(ValidationError, match="prior_operaio_shares"):
        type(rules).model_validate({
            **rules.model_dump(),
            "prior_operaio_shares": {"impiegato": share},
        })
