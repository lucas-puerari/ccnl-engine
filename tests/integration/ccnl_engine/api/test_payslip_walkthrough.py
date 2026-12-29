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
        "minimum": "1.257,46 euro",
        "fixed allowance": "524,22 euro",
        "gross": "1.781,68 euro",
        "worker contributions": "173,86 euro",
        "income tax": "79,97 euro",
        "net": "1.527,85 euro",
        "employer contributions": "536,62 euro",
        "end-of-employment saving": "123,07 euro",
        "employer cost": "2.441,37 euro",
    }
    assert set(shown) == set(amounts)
    pages = {
        path.stem: path.read_text(encoding="utf-8") for path in _PAGES.glob("*.md")
    }
    for label, amount in amounts.items():
        expected = (
            f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        )
        expected += " euro"
        assert shown[label] == expected, label
        assert expected in pages["index"], label
    displayed = set(
        re.findall(r"\b\d{1,3}(?:\.\d{3})*,\d{2} euro\b", "\n".join(pages.values()))
    )
    assert displayed == set(shown.values())
    for page, labels in {
        "contributions": ("worker contributions", "employer contributions"),
        "taxes": ("gross", "worker contributions", "income tax", "net"),
        "severance": ("gross", "end-of-employment saving"),
    }.items():
        for label in labels:
            assert shown[label] in pages[page], (page, label)
