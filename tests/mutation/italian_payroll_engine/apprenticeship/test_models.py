"""The checks on the periods and levels of an apprenticeship track."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage


def _period(start: int, until: int | None) -> dict[str, object]:
    return {"months_from": start, "months_until": until, "percentage": "0.8"}


@pytest.mark.parametrize(
    ("levels", "periods", "message"),
    [
        (
            ("3",),
            [_period(6, 6)],
            "months_until (6) must be strictly greater than months_from (6)",
        ),
        (
            ("3",),
            [_period(6, 12), _period(12, None)],
            "first apprenticeship period must start at months_from=0, got 6",
        ),
        ((), [_period(0, None)], "destination_levels must not be empty"),
        (
            ("3", "3"),
            [_period(0, None)],
            "destination_levels must be unique, got: ['3', '3']",
        ),
    ],
)
def test_a_track_that_does_not_hang_together_is_refused(
    levels: tuple[str, ...], periods: list[dict[str, object]], message: str
) -> None:
    """The one error says what the track must hold."""
    with pytest.raises(ValidationError) as refused:
        ApprenticeshipPercentage.model_validate({
            "name": "track",
            "destination_levels": levels,
            "periods": periods,
        })

    assert [e["msg"] for e in refused.value.errors()] == [f"Value error, {message}"]
