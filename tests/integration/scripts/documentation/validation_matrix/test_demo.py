"""The demo view of the independent comparisons, kept in step with the packets."""

from __future__ import annotations

import json

from scripts.documentation.validation_matrix.demo import _scenario, comparisons, render
from scripts.documentation.validation_matrix.generate import DEMO, matrix
from scripts.provenance.reference_case.check import AXES
from scripts.provenance.validation_packet.check import PACKETS_DIR


def test_a_provider_scenario_lists_its_totals_by_outcome() -> None:
    """Federmeccanica C3: March leaves the employer side to the termination."""
    found = comparisons(matrix())["ccnl"]["metalmeccanico-federmeccanica"]
    (march,) = [s for s in found["scenarios"] if s["scenario"] == "ordinary_month"]

    assert (march["level"], march["period"]) == ("C3", "2026-03")
    packet = PACKETS_DIR / "metalmeccanico-federmeccanica_ordinary_month.json"
    stated = json.loads(packet.read_text(encoding="utf-8"))["versions"]["provider"]
    assert march["provider"] == stated
    assert set(march["matched"]) == {
        "base_salary",
        "gross",
        "employee_contributions",
        "tax",
        "net",
        "tfr",
    }
    assert march["not_compared"] == ["employer_contributions", "employer_cost"]
    (end,) = [s for s in found["scenarios"] if s["scenario"] == "termination"]
    assert {"employer_contributions", "employer_cost"} <= set(end["explained"])
    assert found["uncovered"] == []
    assert set(found["covered"]) | set(found["uncovered"]) == set(AXES)


def test_an_explained_difference_is_kept_apart_from_a_match() -> None:
    """Explained differences cover the total but are no match."""
    packet = {
        "inputs": {
            "scenario": "termination",
            "level_code": "C3",
            "year": 2026,
            "month": 4,
        },
        "versions": {"provider": "test-only"},
        "outputs": [
            {"output": "base_salary", "result": "match"},
            {"output": "gross", "result": "explained_difference"},
            {"output": "employer_cost", "result": "pending"},
        ],
    }

    assert _scenario(packet) == {
        "scenario": "termination",
        "level": "C3",
        "period": "2026-04",
        "provider": "test-only",
        "matched": ["base_salary"],
        "explained": ["gross"],
        "not_compared": ["employer_cost"],
    }


def test_a_ccnl_without_independent_evidence_is_left_out() -> None:
    """The demo reads a missing CCNL as uncovered on every total."""
    view = comparisons(matrix())

    assert view["totals"] == list(AXES)
    assert "concia-unic" not in view["ccnl"]
    table_only = view["ccnl"]["funzioni-locali-aran"]
    assert table_only["scenarios"] == []
    assert table_only["covered"]


def test_the_committed_file_is_the_rendered_one() -> None:
    """``demo/validation.json`` is what the packets render today."""
    text = render(matrix())

    assert json.loads(text) == json.loads(DEMO.read_text(encoding="utf-8"))
    assert text.endswith("\n")
