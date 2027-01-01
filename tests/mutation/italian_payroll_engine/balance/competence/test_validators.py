"""What the absences and episodes of the accrual state are rejected with."""

from __future__ import annotations

from datetime import UTC, date, datetime
from functools import partial

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.competence.validators import checked_spans
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_FIRST = (date(2026, 1, 5), date(2026, 1, 9))
_LATER = (date(2026, 2, 2), date(2026, 2, 2))
_REVERSED = (date(2026, 1, 9), date(2026, 1, 5))
_MORNING = datetime(2026, 1, 5, tzinfo=UTC)


@pytest.mark.parametrize(
    "span",
    [_REVERSED, (_MORNING, datetime(2026, 1, 9, tzinfo=UTC))],
    ids=["reversed", "times"],
)
def test_an_item_that_is_not_a_span_is_named(span: object) -> None:
    """The path of the item and what a span is."""
    assert_refused(
        partial(checked_spans, (span,), "spans"),
        "spans[0] must be a (first day, last day) pair, the first not after the "
        f"last; got {span!r}",
        "spans[0]",
        "accrual_state",
    )


@pytest.mark.parametrize("spans", [(_LATER, _FIRST), (_FIRST, _FIRST)])
def test_spans_out_of_order_or_repeated_are_rejected(spans: object) -> None:
    """The whole list is named."""
    assert_refused(
        partial(checked_spans, spans, "spans"),
        f"spans must be distinct spans, in day order; got {spans!r}",
        "spans",
        "accrual_state",
    )


def test_distinct_spans_in_day_order_are_kept() -> None:
    """A span of one day is a span."""
    assert checked_spans([_FIRST, _LATER], "spans") == (_FIRST, _LATER)


@pytest.mark.parametrize(
    "ids", [("a", "a"), ("b", "a")], ids=["same-id", "out-of-start-order"]
)
def test_episodes_need_distinct_ids_in_start_order(ids: tuple[str, str]) -> None:
    """The message lists the ids as given."""
    first, second = ids
    starts = {"a": date(2026, 1, 5), "b": date(2026, 2, 2)}
    episodes = (
        SicknessEpisode(first, starts[first], starts[first]),
        SicknessEpisode(second, starts[second], starts[second]),
    )

    assert_refused(
        partial(EmploymentAccrualState, sickness_episodes=episodes),
        f"sickness episodes must have distinct ids, in start order; got {list(ids)}",
        "EmploymentAccrualState.sickness_episodes",
        "accrual_state",
    )
