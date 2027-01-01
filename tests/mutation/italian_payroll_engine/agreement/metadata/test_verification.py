"""The review log of a CCNL file: unique entries, oldest first."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.metadata.models import CCNLVerification
from italian_payroll_engine.agreement.metadata.review.models import (
    CCNLReview,
    ReviewerKind,
    ReviewOutcome,
)


def _review(review_id: str, day: date) -> CCNLReview:
    return CCNLReview(
        id=review_id,
        date=day,
        reviewer="maintainer",
        reviewer_kind=next(iter(ReviewerKind)),
        scope="the whole file",
        outcome=next(iter(ReviewOutcome)),
    )


def test_the_latest_review_dates_the_file() -> None:
    """The log is oldest first, so the last entry is the latest."""
    log = (_review("a", date(2026, 1, 5)), _review("b", date(2026, 3, 9)))

    assert CCNLVerification(reviews=log).last_reviewed == date(2026, 3, 9)


def test_a_file_never_reviewed_has_no_date() -> None:
    """An empty log."""
    assert CCNLVerification().last_reviewed is None


def test_two_reviews_of_the_same_day_are_in_order() -> None:
    """Oldest first allows equal dates."""
    day = date(2026, 1, 5)
    log = (_review("a", day), _review("b", day))

    assert CCNLVerification(reviews=log).reviews == log


@pytest.mark.parametrize(
    ("second_id", "second_day", "reason"),
    [
        ("a", date(2026, 2, 1), "ids must be unique"),
        ("b", date(2026, 1, 4), "ordered oldest first"),
    ],
)
def test_a_repeated_id_or_an_older_entry_after_a_newer_one_is_refused(
    second_id: str, second_day: date, reason: str
) -> None:
    """A rule points to a review by its id."""
    log = (_review("a", date(2026, 1, 5)), _review(second_id, second_day))

    with pytest.raises(ValidationError, match=reason):
        CCNLVerification(reviews=log)
