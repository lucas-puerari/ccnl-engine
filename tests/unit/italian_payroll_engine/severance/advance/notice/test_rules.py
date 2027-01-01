"""Notices of a TFR advance beyond the clause: the share and the second advance."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.severance.advance.notice.rules import beyond_clause

if TYPE_CHECKING:
    from italian_payroll_engine.severance.advance.models import TfrAdvanceRule

_D = Decimal


def _rule(once_a_year: bool) -> TfrAdvanceRule:
    """Return an advance rule of 70 per cent of the accrued TFR, no clause section.

    Returns:
        The rule, its provenance carrying no location.
    """
    return cast(
        "TfrAdvanceRule",
        SimpleNamespace(
            max_share=_D("0.70"),
            once_a_year=once_a_year,
            provenance=SimpleNamespace(location=None),
        ),
    )


def test_advance_above_the_share_of_the_accrued_tfr_is_a_notice() -> None:
    """70 per cent of 10,000 of TFR is 7,000: an advance of 7,500 is above it."""
    issues = beyond_clause(_rule(once_a_year=False), _D(7500), _D(10000), _D(0))
    assert [issue.code for issue in issues] == ["tfr_advance_above_share"]
    (issue,) = issues
    assert issue.blocks is False


def test_advance_within_the_share_and_the_year_is_no_notice() -> None:
    """6,000 is within 7,000 and no advance was paid in the year."""
    assert beyond_clause(_rule(once_a_year=True), _D(6000), _D(10000), _D(0)) == ()


def test_second_advance_of_the_year_is_a_notice() -> None:
    """Once a year: an advance of 2,000 after 1,000 already paid is a second one."""
    issues = beyond_clause(_rule(once_a_year=True), _D(2000), _D(10000), _D(1000))
    assert [issue.code for issue in issues] == ["tfr_advance_second_of_year"]


def test_no_once_a_year_limit_allows_a_second_advance() -> None:
    """Without the once-a-year limit, advances already paid raise no notice."""
    assert beyond_clause(_rule(once_a_year=False), _D(2000), _D(10000), _D(1000)) == ()
