"""The engine against the payslips another payroll program generated.

A reference case of kind ``independent_payroll_output`` holds the whole
payslip a program computed on fictitious data, for a CCNL with no real one.
Its inputs are those of a validation packet, so the runner of the packets
computes them; each value is within the tolerance or a stated difference.
"""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Any

from scripts.provenance.reference_case.check import CASES_DIR, load_case
from scripts.provenance.reference_case.generated import compare, is_generated
from tests.knowledge.ccnl_engine.period.services.test_observed_replay import _READERS
from tests.knowledge.ccnl_engine.period.validation_packet.runner import (
    FOLDER,
    compute_result,
)

_CENT = Decimal("0.01")


def _errors(case: dict[str, Any]) -> list[str]:
    result = compute_result(case["inputs"])
    engine = {key: _READERS[key](result).quantize(_CENT) for key in case["expected"]}
    return compare(case, engine)


def test_the_engine_reproduces_every_generated_payslip() -> None:
    """No value differs beyond what its case explains."""
    cases = {path.stem: load_case(path) for path in sorted(CASES_DIR.glob("*.json"))}

    errors = {name: _errors(case) for name, case in cases.items() if is_generated(case)}

    assert not any(errors.values()), errors


def test_the_whole_payslip_is_read_from_the_run() -> None:
    """An ordinary month of the Commercio: a wrong net is reported, the others hold."""
    packet = FOLDER / "commercio-confcommercio_ordinary_month.json"
    inputs = json.loads(packet.read_text(encoding="utf-8"))["inputs"]
    result = compute_result(inputs)
    net = _READERS["period_net"](result).quantize(_CENT)
    case = {
        "inputs": inputs,
        "tolerance": "0.00",
        "expected": {
            "period_gross": str(result.period_gross),
            "period_net": str(net + 1),
        },
    }

    assert _errors(case) == [
        f"period_net: the engine gives {net}, the payslip shows {net + 1}"
    ]
