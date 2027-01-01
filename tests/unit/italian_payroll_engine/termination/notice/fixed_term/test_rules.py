"""The pay left to the term of a fixed-term contract and the share owed."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.causes.types import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.termination.notice.fixed_term.models import FixedTermEnd
from italian_payroll_engine.termination.notice.fixed_term.rules import (
    closure_covered,
    months_left,
    owed_share,
)
from italian_payroll_engine.termination.notice.models import NoticeRules

_D = TerminationCause.DISMISSAL
_CLOSURE = DismissalGround.CLOSURE


@pytest.mark.parametrize(
    ("ended", "term", "months"),
    [
        (date(2026, 8, 15), date(2026, 9, 30), Decimal("1.5")),
        (date(2026, 6, 30), date(2026, 9, 30), Decimal(3)),
        (date(2026, 9, 15), date(2026, 9, 30), Decimal("0.5")),
        (date(2026, 9, 30), date(2026, 9, 30), Decimal(0)),
        (date(2026, 10, 2), date(2026, 9, 30), Decimal(0)),
        (date(2026, 1, 31), date(2026, 3, 15), Decimal("1.5")),
        (date(2026, 1, 31), date(2026, 2, 28), Decimal(1)),
        (date(2026, 1, 31), date(2026, 2, 1), Decimal(1) / 30),
    ],
    ids=[
        "month-and-half",
        "whole-months",
        "half-month",
        "at-term",
        "past-term",
        "february-and-half-march",
        "whole-february",
        "one-day-left",
    ],
)
def test_months_left_count_months_and_thirtieths(
    ended: date, term: date, months: Decimal
) -> None:
    """All 28 days of February count as one month; a day alone is a thirtieth."""
    assert months_left(ended, term) == months


def _rule(closure: str | None) -> FixedTermEnd:
    return FixedTermEnd(
        closure_share=None if closure is None else Decimal(closure),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


@pytest.mark.parametrize(
    ("closure", "cause", "just", "ground", "seasonal", "share"),
    [
        (None, _D, False, None, False, "1"),
        ("0.5", _D, False, _CLOSURE, False, "1"),
        ("0.5", _D, True, _CLOSURE, True, "0.5"),
        ("0.5", _D, True, DismissalGround.JUSTIFIED_REASON, True, "0.5"),
        ("0.5", _D, True, _CLOSURE, False, None),
        ("0.5", _D, True, None, True, None),
        ("0.5", _D, True, DismissalGround.INCAPACITY, True, None),
        (None, _D, True, _CLOSURE, True, None),
        ("0.5", _D, None, _CLOSURE, True, None),
        ("0.5", TerminationCause.RESIGNATION, False, None, True, None),
        ("0.5", TerminationCause.MUTUAL_AGREEMENT, None, None, True, None),
    ],
)
def test_the_share_owed(
    closure: str | None,
    cause: TerminationCause,
    just: bool | None,
    ground: DismissalGround | None,
    seasonal: bool,
    share: str | None,
) -> None:
    """All on an unjustified dismissal, the closure share on a seasonal closure."""
    owed = owed_share(_rule(closure), cause, just, ground, covered=seasonal)

    assert owed == (None if share is None else Decimal(share))


def _notice(rule: FixedTermEnd | None) -> NoticeRules:
    return NoticeRules.model_construct(
        bands=(),
        fixed_term_end=rule,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


@pytest.mark.parametrize(
    ("subsector", "seasonal", "covered"),
    [("a", False, True), ("b", False, False), (None, False, False), ("b", True, True)],
)
def test_the_businesses_the_closure_share_covers(
    subsector: str | None, *, seasonal: bool, covered: bool
) -> None:
    """A seasonal business, or a sub-sector owed it whatever the business."""
    rule = _rule("0.5").model_copy(update={"closure_subsectors": ("a",)})
    rules = _notice(rule)

    assert closure_covered(rules, subsector, seasonal=seasonal) is covered


@pytest.mark.parametrize("rules", [None, _notice(None)])
def test_no_clause_covers_a_seasonal_business_alone(rules: NoticeRules | None) -> None:
    """Without the clause the option of the employer decides."""
    assert closure_covered(rules, "a", seasonal=False) is False
    assert closure_covered(rules, "a", seasonal=True) is True
