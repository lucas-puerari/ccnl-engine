"""Unit tests for the documentation generator helpers.

Targets field-name bugs since corrected: ``_latest_value`` and
``_latest_date`` previously sorted and read by ``"from"`` instead of
``"valid_from"``; apprenticeship periods must all be shown in order.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Import gen_contract_pages via importlib to avoid sys.path manipulation that
# would cause mypy to see the file under two different module names.
# ---------------------------------------------------------------------------
_MOD_PATH = (
    Path(__file__).parents[6]
    / "scripts"
    / "documentation"
    / "contract_page"
    / "generate.py"
)
_spec = importlib.util.spec_from_file_location("gen_contract_pages", _MOD_PATH)
assert _spec is not None
assert _spec.loader is not None
_gen = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("gen_contract_pages", _gen)
_spec.loader.exec_module(_gen)
_latest_value = _gen._latest_value
_latest_date = _gen._latest_date
_render_one_track = _gen._render_one_track
_render_sources = _gen._render_sources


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
# Apprenticeship phases
# ---------------------------------------------------------------------------


def test_track_shows_every_period() -> None:
    """Every phase has month bounds and remuneration."""
    result = _render_one_track({
        "name": "Track",
        "type": "percentage",
        "destination_levels": ["3"],
        "periods": [
            {"months_from": 0, "months_until": 9, "percentage": "0.85"},
            {"months_from": 9, "months_until": None, "percentage": "1.00"},
        ],
    })
    assert "| 0 | 9 | 0.85 |" in result
    assert "| 9 | end of track | 1.00 |" in result
    assert "Destination levels: `3`" in result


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
        assert table.count("not available") == 3
