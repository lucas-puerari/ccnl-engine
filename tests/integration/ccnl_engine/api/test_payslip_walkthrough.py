"""Keep every worked euro amount in the payslip guides in step with the engine."""

from __future__ import annotations

import re
import runpy
from pathlib import Path

_ROOT = Path(__file__).parents[4]
_EXAMPLE = _ROOT / "docs/examples/payslip_walkthrough/example.py"
_PAGES = _ROOT / "docs/payslip"


def test_payslip_amounts_match_calculation() -> None:
    """The worked example must produce each displayed amount."""
    amounts = runpy.run_path(str(_EXAMPLE))["amounts"]()
    shown = {
        "minimum": "€1257.46",
        "fixed allowance": "€524.22",
        "gross": "€1781.68",
        "worker contributions": "€173.86",
        "income tax": "€79.97",
        "net": "€1527.85",
        "employer contributions": "€536.62",
        "end-of-employment saving": "€123.07",
        "employer cost": "€2441.37",
    }
    assert set(shown) == set(amounts)
    pages = "\n".join(path.read_text(encoding="utf-8") for path in _PAGES.glob("*.md"))
    for label, amount in amounts.items():
        expected = f"€{amount:.2f}"
        assert shown[label] == expected, label
        assert expected in pages, label
    displayed = set(re.findall(r"€\d+(?:\.\d+)?", pages))
    assert displayed == set(shown.values())
