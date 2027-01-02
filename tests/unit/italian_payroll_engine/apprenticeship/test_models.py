"""Tests for apprenticeship track models.

Each class targets a specific validator branch to satisfy 100 % branch coverage.
"""

from decimal import Decimal

import pytest
from pydantic import TypeAdapter, ValidationError

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipTrack,
    ApprenticeshipUnderClassification,
    SectorDestinations,
)

_ta: TypeAdapter[ApprenticeshipTrack] = TypeAdapter(ApprenticeshipTrack)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _pct_period(
    months_from: int,
    months_until: int | None,
    pct: str = "0.80",
) -> dict[str, object]:
    return {"months_from": months_from, "months_until": months_until, "percentage": pct}


def _uc_period(
    months_from: int,
    months_until: int | None,
    levels_below: int = 1,
) -> dict[str, object]:
    return {
        "months_from": months_from,
        "months_until": months_until,
        "levels_below": levels_below,
    }


def _pct_track(*periods: dict[str, object]) -> dict[str, object]:
    return {
        "type": "percentage",
        "name": "standard",
        "destination_levels": ["4"],
        "periods": list(periods),
    }


def _uc_track(*periods: dict[str, object]) -> dict[str, object]:
    return {
        "type": "under_classification",
        "name": "standard",
        "destination_levels": ["4"],
        "periods": list(periods),
    }


# ---------------------------------------------------------------------------
# Period validators
# ---------------------------------------------------------------------------


class TestPeriodValidators:
    """Bounds, percentage range and extra-key rejection on single periods."""

    def test_open_ended_accepted(self) -> None:
        """months_until=None is always accepted."""
        track = _ta.validate_python(_pct_track(_pct_period(0, None)))
        assert isinstance(track, ApprenticeshipPercentage)
        assert track.periods[0].months_until is None

    @pytest.mark.parametrize("until", [6, 5])
    def test_months_until_not_after_from_raises(self, until: int) -> None:
        """months_until <= months_from must raise (both period types)."""
        with pytest.raises(ValidationError, match="strictly greater"):
            _ta.validate_python(
                _pct_track(_pct_period(6, until), _pct_period(until, None))
            )
        with pytest.raises(ValidationError, match="strictly greater"):
            _ta.validate_python(
                _uc_track(_uc_period(6, until), _uc_period(until, None))
            )

    @pytest.mark.parametrize("pct", ["0", "-0.1", "1.01"])
    def test_percentage_out_of_range_raises(self, pct: str) -> None:
        """Percentage must be in (0, 1]."""
        with pytest.raises(ValidationError, match=r"percentage must be in \(0, 1\]"):
            _ta.validate_python(_pct_track(_pct_period(0, None, pct)))

    def test_percentage_one_accepted(self) -> None:
        """100% (no wage reduction) is a legitimate percentage."""
        track = _ta.validate_python(_pct_track(_pct_period(0, None, "1.00")))
        assert isinstance(track, ApprenticeshipPercentage)
        assert track.periods[0].percentage == Decimal("1.00")

    def test_negative_months_from_raises(self) -> None:
        """months_from must be >= 0."""
        with pytest.raises(ValidationError):
            _ta.validate_python(_pct_track(_pct_period(-1, None)))

    def test_extra_key_raises(self) -> None:
        """Unknown keys (e.g. legacy pay_level_code) are rejected."""
        with pytest.raises(ValidationError, match="Extra inputs"):
            _ta.validate_python(
                _uc_track({**_uc_period(0, None), "pay_level_code": "3"})
            )


# ---------------------------------------------------------------------------
# Period sequence validator (shared by both track types)
# ---------------------------------------------------------------------------


class TestPeriodSequence:
    """Contiguity, start at zero and open-ended last period."""

    def test_empty_periods_raises(self) -> None:
        """An empty periods list must raise."""
        with pytest.raises(ValidationError, match="must not be empty"):
            _ta.validate_python(_pct_track())
        with pytest.raises(ValidationError, match="must not be empty"):
            _ta.validate_python(_uc_track())

    def test_first_period_not_at_zero_raises(self) -> None:
        """The first period must start at months_from=0."""
        with pytest.raises(ValidationError, match="must start at months_from=0"):
            _ta.validate_python(_pct_track(_pct_period(6, None)))

    def test_non_last_open_ended_raises(self) -> None:
        """An intermediate open-ended period must raise."""
        with pytest.raises(ValidationError, match="only the last item"):
            _ta.validate_python(_pct_track(_pct_period(0, None), _pct_period(12, None)))

    def test_gap_raises(self) -> None:
        """A gap between consecutive periods must raise."""
        with pytest.raises(ValidationError, match="does not match next start"):
            _ta.validate_python(_uc_track(_uc_period(0, 12), _uc_period(18, None)))

    def test_closed_last_period_raises(self) -> None:
        """The last period must be open-ended."""
        with pytest.raises(ValidationError, match="last item must have no end"):
            _ta.validate_python(_uc_track(_uc_period(0, 12), _uc_period(12, 24)))

    def test_two_contiguous_periods_valid(self) -> None:
        """Two contiguous periods with an open-ended last are valid."""
        track = _ta.validate_python(
            _uc_track(_uc_period(0, 12, 2), _uc_period(12, None, 1))
        )
        assert isinstance(track, ApprenticeshipUnderClassification)
        assert [p.levels_below for p in track.periods] == [2, 1]
        assert track.periods[0].midpoint_to_destination is False


# ---------------------------------------------------------------------------
# Destination levels
# ---------------------------------------------------------------------------


class TestDestinationLevels:
    """destination_levels must be non-empty and unique."""

    def test_empty_raises(self) -> None:
        """An empty destination_levels list must raise."""
        track = _pct_track(_pct_period(0, None))
        track["destination_levels"] = []
        with pytest.raises(
            ValidationError, match="destination_levels must not be empty"
        ):
            _ta.validate_python(track)

    def test_duplicate_raises(self) -> None:
        """Duplicate destination levels must raise."""
        track = _uc_track(_uc_period(0, None))
        track["destination_levels"] = ["4", "4"]
        with pytest.raises(ValidationError, match="destination_levels must be unique"):
            _ta.validate_python(track)

    def test_multiple_destinations_valid(self) -> None:
        """A track may serve several destination levels."""
        track = _pct_track(_pct_period(0, None))
        track["destination_levels"] = ["3", "4"]
        parsed = _ta.validate_python(track)
        assert parsed.destination_levels == ("3", "4")


@pytest.mark.parametrize(
    ("levels", "message"),
    [
        ([], "destination_levels must not be empty"),
        (["3", "3"], "destination_levels must be unique"),
    ],
)
def test_the_levels_of_a_sector_hang_together_too(
    levels: list[str], message: str
) -> None:
    """A sub-sector opens some levels, each once."""
    provenance = {"status": "missing", "note": "test"}
    with pytest.raises(ValidationError, match=message):
        SectorDestinations.model_validate({"levels": levels, "provenance": provenance})


def _period(start: int, until: int | None) -> dict[str, object]:
    return {"months_from": start, "months_until": until, "percentage": "0.8"}


@pytest.mark.parametrize(
    ("levels", "periods", "message", "extra"),
    [
        (
            ("3",),
            [_period(6, 6)],
            "months_until (6) must be strictly greater than months_from (6)",
            {},
        ),
        (
            ("3",),
            [_period(6, 12), _period(12, None)],
            "first apprenticeship period must start at months_from=0, got 6",
            {},
        ),
        ((), [_period(0, None)], "destination_levels must not be empty", {}),
        (
            ("3", "3"),
            [_period(0, None)],
            "destination_levels must be unique, got: ['3', '3']",
            {},
        ),
        (("3",), [], "apprenticeship periods: sequence must not be empty", {}),
        (
            ("3",),
            [_period(0, None)],
            "a suspension extension requires training_months",
            {"suspension_extension_over_days": 10},
        ),
        (
            ("3",),
            [_period(0, None)],
            "suspension_extension_total_days needs suspension_extension_over_days",
            {"suspension_extension_total_days": 60},
        ),
    ],
)
def test_a_track_that_does_not_hang_together_is_refused(
    levels: tuple[str, ...],
    periods: list[dict[str, object]],
    message: str,
    extra: dict[str, object],
) -> None:
    """The one error says what the track must hold."""
    with pytest.raises(ValidationError) as refused:
        ApprenticeshipPercentage.model_validate({
            "name": "track",
            "destination_levels": levels,
            "periods": periods,
            **extra,
        })

    assert [e["msg"] for e in refused.value.errors()] == [f"Value error, {message}"]
