"""The helpers of the technical register read the latest period of a value.

``_latest_value`` and ``_latest_date`` sort by ``valid_from``: an earlier
version read ``"from"`` and picked the wrong period.
"""

from __future__ import annotations

from typing import Any

from scripts.documentation.contract_page.register import (
    _latest_date,
    _latest_value,
    _render_sources,
)


def _period(valid_from: str, amount: str) -> dict[str, Any]:
    return {"valid_from": valid_from, "valid_until": None, "amount": amount}


# ---------------------------------------------------------------------------
# _latest_value
# ---------------------------------------------------------------------------


class TestLatestValue:
    """_latest_value returns the amount from the chronologically last period."""

    def test_empty_periods_returns_none(self) -> None:
        """Empty list returns None."""
        assert _latest_value([]) is None

    def test_single_period_returns_its_amount(self) -> None:
        """Single-period list returns that period's amount."""
        assert _latest_value([_period("2024-01-01", "1000.00")]) == "1000.00"

    def test_sorts_by_valid_from(self) -> None:
        """Two periods: the later valid_from period is chosen."""
        periods = [
            _period("2025-01-01", "1100.00"),
            _period("2024-01-01", "1000.00"),
        ]
        assert _latest_value(periods) == "1100.00"

    def test_falls_back_to_value_key(self) -> None:
        """Periods with 'value' instead of 'amount' are handled."""
        p = {"valid_from": "2024-01-01", "valid_until": None, "value": "42.00"}
        assert _latest_value([p]) == "42.00"


# ---------------------------------------------------------------------------
# _latest_date
# ---------------------------------------------------------------------------


class TestLatestDate:
    """_latest_date returns the valid_from of the chronologically last period."""

    def test_empty_periods_returns_none(self) -> None:
        """Empty list returns None."""
        assert _latest_date([]) is None

    def test_single_period_returns_its_valid_from(self) -> None:
        """Single period: returns its valid_from."""
        assert _latest_date([_period("2024-01-01", "1000")]) == "2024-01-01"

    def test_chooses_latest_valid_from(self) -> None:
        """Two periods: the later valid_from is returned."""
        periods = [
            _period("2025-01-01", "1100"),
            _period("2024-01-01", "1000"),
        ]
        assert _latest_date(periods) == "2025-01-01"


# ---------------------------------------------------------------------------
# _render_sources
# ---------------------------------------------------------------------------


class TestRenderSources:
    """Only a public HTTP address becomes a link."""

    def test_http_url_is_a_link(self) -> None:
        """An https source links to its address."""
        table = _render_sources([{"title": "T", "url": "https://example.org/x"}])
        assert "[↗](https://example.org/x)" in table

    def test_local_file_and_placeholder_are_text(self) -> None:
        """A file name or the unavailable placeholder is shown as text."""
        table = _render_sources([
            {"title": "A", "url": "file:ccnl.txt"},
            {"title": "B", "url": "unavailable"},
            {"title": "C"},
        ])
        assert "](" not in table
        assert table.count("non disponibile") == 3
