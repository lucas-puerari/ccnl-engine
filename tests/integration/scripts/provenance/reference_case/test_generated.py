"""What a case on a payslip of another payroll program must state and match."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from scripts.provenance.reference_case.check import verification_errors
from scripts.provenance.reference_case.generated import is_generated, packet_of
from tests.integration.scripts.provenance.reference_case.payslip import (
    generated_case,
    packet,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    Change = Callable[[dict[str, Any]], None]


def test_a_complete_case_is_valid(tmp_path: Path) -> None:
    """The case and its packet tell the same comparison."""
    assert verification_errors(generated_case(tmp_path)) == []


def _top(**change: object) -> Change:
    return lambda case: case.update(change)


def _expected(**change: object) -> Change:
    return lambda case: case["expected"].update(change)


def _cause(**change: object) -> Change:
    return lambda case: case["differences"]["net"][0].update(change)


def _without_tfr(case: dict[str, Any]) -> None:
    case["axes"].remove("tfr")
    del case["expected"]["tfr_accrual"]


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        (_without_tfr, "a generated payslip must compare tfr"),
        (_top(tolerance="0.06"), "at most 0.05"),
        (_expected(tfr_accrual="69.98"), "'tfr' differs by 0.02, which no cause"),
        (_expected(tfr_accrual="n/a"), "'tfr' requires the amounts"),
        (_top(differences={}), "'net' needs causes exactly when"),
        (_top(differences={}), "'net' differs by -11.50, which no cause"),
        (_top(differences={"net": None}), "'net' needs causes exactly when"),
        (_top(differences={"net": "a holiday"}), "explain 0, the difference is -11.50"),
        (_top(differences={"tax": []}), "'tax' needs causes exactly when"),
        (_top(differences={"bonus": []}), "of 'bonus' explains no expected value"),
        (_cause(amount="-0.40"), "explain -11.44, the difference is -11.50"),
        (_cause(amount=None), "a cause of 'net' requires 'amount'"),
        (_cause(quote=" "), "a cause of 'net' requires 'quote'"),
        (_cause(document=None), "a cause of 'net' requires 'document'"),
        (_cause(page=None), "a cause of 'net' requires 'page'"),
        (_top(verification="source_linked"), "makes a 'verified' case"),
    ],
)
def test_an_incomplete_case_is_refused(
    change: Change, reason: str, tmp_path: Path
) -> None:
    """Each amount is within the tolerance or explained in full, with a text."""
    case = generated_case(tmp_path)
    change(case)

    errors = verification_errors(case)

    assert any(reason in error for error in errors), errors


def _output(name: str, **change: object) -> Change:
    def apply(content: dict[str, Any]) -> None:
        next(o for o in content["outputs"] if o["output"] == name).update(change)

    return apply


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        (_top(artifact={"kind": "engine_provisional"}), "packet of kind"),
        (_top(versions={"provider": "Payroll 1.2"}), "ISO date of the tables"),
        (_top(outputs=None), "no usable result for 'tax'"),
        (_output("tax", result="pending"), "the program must compute 'tax'"),
        (_output("tfr", result="engine_bug"), "no usable result for 'tfr'"),
        (_output("gross", explanation=""), "must say why 'gross' is pending"),
        (_output("net", result="match"), "'net' needs causes exactly when"),
        (_output("net", value="798.51"), "the difference is -11.49"),
        (_output("tfr", value=None), "'tfr' requires the amounts"),
    ],
)
def test_a_packet_that_does_not_back_the_case_is_refused(
    change: Change, reason: str, tmp_path: Path
) -> None:
    """The packet says what the program computed and what the engine gives."""
    content = packet()
    change(content)

    errors = verification_errors(generated_case(tmp_path, content))

    assert any(reason in error for error in errors), errors


def test_only_the_kind_marks_a_generated_payslip(tmp_path: Path) -> None:
    """A real payslip reads no packet, and neither does a missing file."""
    case = generated_case(tmp_path)
    assert is_generated(case)
    assert packet_of(case) == packet()

    (tmp_path / "packet.json").unlink()
    assert packet_of(case) == {}
    assert packet_of({"source": {"kind": "provider_output"}}) == {}
    case["source"]["kind"] = "observed_payslip"
    assert not is_generated(case)
    assert packet_of(case) == {}
