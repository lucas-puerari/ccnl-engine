"""The validation matrix: what validates each CCNL, kept in step with the data."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from scripts.documentation.validation_matrix import generate
from scripts.documentation.validation_matrix.demo import render
from scripts.documentation.validation_matrix.generate import (
    PAGE,
    Row,
    build_page,
    main,
    matrix,
    summary,
)
from scripts.provenance.reference_case.check import AXES, AXIS_OF, CaseEvidence
from scripts.provenance.replay.check import credited_records
from scripts.provenance.validation_packet.check import PACKETS_DIR

if TYPE_CHECKING:
    from pathlib import Path


_CRAFT = "pulizia-artigianato-confartigianato"


def test_the_page_is_up_to_date() -> None:
    """The committed page is the one the data render."""
    assert main(["--check"]) == 0


def test_every_verified_ccnl_is_listed_with_evidence() -> None:
    """A verified CCNL has evidence from a reference case."""
    rows = matrix()
    verified = [
        c for c, r in rows.items() if r.readiness in {"ai_verified", "human_verified"}
    ]

    assert verified
    assert all(rows[c].has_evidence for c in verified)
    assert rows["metalmeccanico-federmeccanica"].has_evidence


def test_the_independence_of_each_kind_of_evidence_is_kept_apart() -> None:
    """Metalmeccanico has all three kinds; a source-linked case is no output."""
    metal = matrix()["metalmeccanico-federmeccanica"]
    concia = matrix()["concia-unic"]

    assert metal.independence == {"hand oracle", "provider output", "source-linked"}
    assert {"termination", "extra month"} <= metal.cycles
    assert {"tfr", "employer_cost", "net"} <= metal.outputs.keys()
    assert concia.independence == {"source-linked"}


def test_an_output_keeps_the_independence_of_its_own_evidence() -> None:
    """A provider output on the net lends nothing to the employer cost."""
    row = _row()
    row.pin(["net"], "provider output")
    row.pin(["employer_cost"], "hand oracle")

    assert row.covered("net", "provider output")
    assert row.covered("employer_cost", "hand oracle")
    assert not row.covered("employer_cost", "provider output")


def test_the_page_shows_the_strongest_independence_of_each_output() -> None:
    """A row with a provider base salary and a hand-oracle net says so."""
    row = _row()
    row.pin(["base_salary", "net"], "hand oracle")
    row.pin(["base_salary"], "provider output")
    row.sources.add("primary")

    page = build_page({"x": row})

    assert "base_salary (risultato esterno), net (calcolo manuale)" in page
    assert "net (risultato esterno)" not in page


def _row() -> Row:
    return Row(
        readiness="ai_verified", last_review="non indicato", review_due="non indicato"
    )


def test_a_generated_payslip_is_named_and_credits_nothing_by_itself(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The source names it; the totals come from its validation packet."""
    case = CaseEvidence("a", "verified", ("net",), (), "provider_output")
    monkeypatch.setattr(generate, "_agreements", lambda: {"a": _row()})
    monkeypatch.setattr(generate, "index", lambda: {"a": (case,)})
    for other in ("_add_payslips", "_add_oracles", "_add_packets"):
        monkeypatch.setattr(generate, other, lambda _: None)

    row = matrix()["a"]

    assert row.sources == {"payslip generated on fictitious data"}
    assert not row.outputs


def test_fixed_allowances_do_not_cover_the_gross() -> None:
    """The allowances are a component of the gross, listed apart from it."""
    row = _row()
    row.pin(["base_salary", "fixed_allowances"], "provider output")

    assert row.outputs.keys() == {"base_salary"}
    assert row.components.keys() == {"fixed_allowances"}


def test_an_inps_rate_does_not_cover_the_contributions() -> None:
    """A rate fixes how contributions are computed, not their amount."""
    row = _row()
    row.pin(["employee_inps_rate", "employer_inps_rate"], "provider output")

    assert row.outputs == {}
    assert row.rules.keys() == {"employee_inps_rate", "employer_inps_rate"}


@pytest.mark.parametrize("axis", AXES)
def test_each_complete_total_covers_its_output(axis: str) -> None:
    """A compared total lands in the totals, nowhere else."""
    row = _row()
    row.pin([axis], "hand oracle")

    assert row.outputs == {axis: {"hand oracle"}}
    assert row.components == row.rules == {}


def test_an_unknown_label_fails() -> None:
    """A label that is no total, component or rule is a typo, not evidence."""
    with pytest.raises(ValueError, match="'contributions'"):
        _row().pin(["contributions"], "hand oracle")


def test_an_unknown_independence_fails() -> None:
    """Independence is one of the three kinds, never free text."""
    with pytest.raises(ValueError, match="'provider'"):
        _row().pin(["net"], "provider")


def test_the_replayed_components_and_rates_stay_apart_from_the_totals() -> None:
    """The commercio payslips pin a rate, never the contributions it sets.

    The row of commercio also holds the totals of its hand oracles, so the
    replays are pinned on a row of their own.
    """
    row = _row()
    for replay in credited_records(datetime.now(tz=UTC).date()).values():
        if replay["inputs"]["ccnl_id"] == "commercio-confcommercio":
            row.pin((AXIS_OF[key] for key in replay["expected"]), "provider output")

    assert "employee_inps_rate" in row.rules
    assert not row.outputs.keys() & {"employee_contributions", "employer_contributions"}


def test_divergences_show_their_decision() -> None:
    """The logistica blocker and the p25 fix appear as outcomes."""
    rows = matrix()

    assert "blocker" in rows["logistica-trasporto-confetra"].outcomes
    assert {"engine bug fixed", "explained variance"} <= rows[
        "commercio-confcommercio"
    ].outcomes


def test_a_packet_pins_its_outputs_with_its_independence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each covered triple of a validation packet lands on its CCNL row."""
    triple = ("commercio-confcommercio", "net", "provider output")
    monkeypatch.setattr(
        "scripts.documentation.validation_matrix.generate.coverage",
        lambda **_: {triple},
    )

    row = matrix()["commercio-confcommercio"]

    assert row.covered("net", "provider output")
    assert "validation packet" in row.sources


def test_a_stale_page_fails_the_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``--check`` fails on a page that differs, and writing fixes it.

    The page and the demo view are written under ``tmp_path``: the test
    passes on a read-only checkout.
    """
    page = tmp_path / "validation-matrix.md"
    page.write_text("stale", encoding="utf-8")
    monkeypatch.setattr("scripts.documentation.validation_matrix.generate.PAGE", page)
    demo = tmp_path / "validation.json"
    monkeypatch.setattr("scripts.documentation.validation_matrix.generate.DEMO", demo)

    assert main(["--check"]) == 1
    assert main([]) == 0
    assert page.read_text(encoding="utf-8") == build_page(matrix())
    assert demo.read_text(encoding="utf-8") == render(matrix())
    assert PAGE.name == page.name


def test_the_summary_lists_each_provider_comparison() -> None:
    """Federmeccanica C3: six totals matched by the provider, two not compared."""
    packet = PACKETS_DIR / "metalmeccanico-federmeccanica_ordinary_month.json"
    provider = json.loads(packet.read_text(encoding="utf-8"))["versions"]["provider"]
    block = summary(matrix())

    start = "| `metalmeccanico-federmeccanica` | C3 | ordinary month"
    row = next(line for line in block.splitlines() if line.startswith(start))
    assert "ordinary month, 2026-03, dati fittizi" in row
    assert provider in row
    assert "base_salary, gross, employee_contributions, tax, net, tfr" in row
    assert row.endswith("| nessuno | employer_contributions, employer_cost |")


def test_the_summary_names_verified_ccnls_without_an_employer_cost() -> None:
    """The care homes lack an independent employer cost comparison."""
    rows = matrix()
    every = "Il costo del datore ha un confronto indipendente per ogni CCNL verificato."
    typed = "istituzioni-servizi-socio-assistenziali-anaste"
    assert (
        f"Il costo del datore non ha un confronto indipendente per `{typed}` "
        "tra i CCNL verificati."
    ) in summary(rows).splitlines()

    rows[typed].readiness = "draft"
    assert every in summary(rows).splitlines()

    rows["multiservizi-anip"].readiness = "human_verified"

    lines = summary(rows).splitlines()
    assert every not in lines
    assert (
        "Il costo del datore non ha un confronto indipendente per "
        "`multiservizi-anip` tra i CCNL verificati."
    ) in lines


def test_an_explained_difference_has_its_own_column() -> None:
    """The termination: base salary matched, seven gaps explained."""
    block = summary(matrix())

    row = next(line for line in block.splitlines() if "termination, 2026-04" in line)
    assert row.endswith(
        "| base_salary | gross, employee_contributions, employer_contributions, "
        "tax, net, tfr, employer_cost | nessuno |"
    )


def test_each_verified_total_shows_its_strongest_proof() -> None:
    """A provider match and an explained difference outrank a hand oracle."""
    row = generate.Row(readiness="ai_verified", last_review="", review_due="")
    row.pin(["base_salary", "net"], "provider output")
    row.pin(["gross"], "provider output")
    row.explained.add("gross")
    row.pin(["gross", "net", "tax"], "hand oracle")

    lines = generate.verified_coverage({"x": row})
    table = next(line for line in lines if line.startswith("| `x`"))

    assert table.split(" | ")[1:4] == ["indipendente", "spiegato", "nessuno"]
    assert table.rstrip(" |").split(" | ")[5] == "calcolo manuale"
    assert lines[-1] == (
        "Totali con un confronto indipendente: 2 su 8; netto 1 su 1; "
        "costo del datore 0 su 1."
    )


def test_the_limits_of_a_provider_output_stand_beside_their_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Pulizia artigianato declares four; without any there is no table."""
    head = "| CCNL | Non provato | Prova nel testo |"
    lines = summary(matrix()).splitlines()

    found = lines[lines.index(head) + 2 :]
    listed = [x for x in found if x.startswith(f"| `{_CRAFT}` | seniority increments")]
    assert len(listed) == 1
    assert "one every 24 months" in listed[0]

    rows = matrix()
    monkeypatch.setattr(generate, "PACKETS_DIR", tmp_path)
    assert head not in summary(rows)


def test_an_explained_difference_is_no_independent_match() -> None:
    """Turismo: the TFR matches the provider, a payslip the base; the rest is explained."""
    row = matrix()["turismo-federalberghi"]

    assert row.explained == {
        "gross",
        "employee_contributions",
        "employer_contributions",
        "tax",
        "net",
        "employer_cost",
    }
    assert row.covered("net", "provider output")
    assert "- `turismo-federalberghi`: base_salary, tfr\n" in summary(matrix())


def test_a_match_in_another_scenario_beats_an_explained_difference() -> None:
    """Federmeccanica: March matches the net the termination explains.

    Only the employer totals, which March does not compare, stay explained.
    """
    assert matrix()["metalmeccanico-federmeccanica"].explained == {
        "employer_contributions",
        "employer_cost",
    }


def test_a_draft_ccnl_is_not_counted() -> None:
    """Only verified CCNLs enter the proof table and its counts."""
    row = generate.Row(readiness="draft", last_review="", review_due="")
    row.pin(["net"], "provider output")

    lines = generate.verified_coverage({"x": row})
    assert lines[-1].startswith("Totali con un confronto indipendente: 0 su 0")
