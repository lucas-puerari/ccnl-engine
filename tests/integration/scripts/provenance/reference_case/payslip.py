"""A valid case on a payslip another payroll program generated."""

from __future__ import annotations

from typing import Any

__all__ = ["generated_case"]


def generated_case() -> dict[str, Any]:
    """Return a new case: gross and contributions typed, the net explained.

    Returns:
        The case of CCNL ``x``, free to change.
    """
    text = {"document": "Circular", "page": "p. 3", "quote": "from the next month"}
    return {
        "verification": "verified",
        "axes": ["gross", "employee_contributions", "tax", "net", "tfr"],
        "source": {
            "kind": "independent_payroll_output",
            "program": "Payroll",
            "version": "1.2",
            "tables_dated": "2026-01-31",
            "sha256": "a" * 64,
            "data": "fictitious",
            "entered": ["gross", "employee_contributions"],
            "computed": ["tax", "net", "tfr"],
            "verified_by": "claude-opus-5-6",
            "verified_at": "2026-12-23",
            "independence": "pay table and rate typed, the rest computed",
        },
        "tolerance": "0.01",
        "inputs": {"ccnl_id": "x"},
        "expected": {
            "period_gross": "1000.00",
            "employee_contributions": "90.00",
            "period_tax": "100.00",
            "period_net": "810.00",
            "tfr_accrual": "70.00",
        },
        "differences": {
            "period_net": {
                "engine": "798.50",
                "causes": [
                    {"amount": "-0.46", "explanation": "a holiday", **text},
                    {"amount": "-11.04", "explanation": "a credit", **text},
                ],
            }
        },
    }
