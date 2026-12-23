"""A valid case on a payslip another payroll program generated."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path

__all__ = ["generated_case", "packet"]


def packet() -> dict[str, Any]:
    """Return a new packet: gross and contributions typed, the net explained.

    Returns:
        The parts of a packet of CCNL ``x`` that a case reads.
    """
    results = {
        "gross": ("1000.00", "pending"),
        "employee_contributions": ("90.00", "pending"),
        "tax": ("100.00", "match"),
        "net": ("798.50", "explained_difference"),
        "tfr": ("70.00", "match"),
    }
    return {
        "artifact": {"kind": "provider_output"},
        "versions": {"provider": "Payroll 1.2, tables of 2026-01-31"},
        "inputs": {"ccnl_id": "x"},
        "outputs": [
            {"output": o, "value": v, "result": r, "explanation": "typed by us"}
            for o, (v, r) in results.items()
        ],
    }


def generated_case(
    folder: Path, content: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Write a packet and return a new case that names it.

    Args:
        folder: Where the packet is written.
        content: The packet; that of :func:`packet` when omitted.

    Returns:
        The case, free to change.
    """
    path = folder / "packet.json"
    path.write_text(json.dumps(content or packet()), encoding="utf-8")
    text = {"document": "Circular", "page": "p. 3", "quote": "from the next month"}
    return {
        "verification": "verified",
        "axes": ["gross", "employee_contributions", "tax", "net", "tfr"],
        "source": {
            "kind": "provider_output",
            "path": str(path),
            "verified_by": "claude-opus-5-6",
            "verified_at": "2026-12-23",
            "independence": "pay table and rate typed, the rest computed",
        },
        "tolerance": "0.01",
        "expected": {
            "period_gross": "1000.00",
            "employee_contributions": "90.00",
            "period_tax": "100.00",
            "period_net": "810.00",
            "tfr_accrual": "70.00",
        },
        "differences": {
            "net": [{"amount": "-0.46", **text}, {"amount": "-11.04", **text}]
        },
    }
