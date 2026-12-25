"""Seed the census from the open limitations and the weak rules."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.agreement.census.models import Census, RuleState
from ccnl_engine.catalog.loaders import list_contracts, load_ccnl
from ccnl_engine.limitation.loaders import load_engine_limitations
from ccnl_engine.limitation.models import (
    LimitationStatus,
    ModelLimitation,
)
from ccnl_engine.limitation.search.models import SearchedDocument
from scripts.census import generate
from scripts.completeness import report
from scripts.provenance.evidence.check import snapshot
from scripts.provenance.rules import PayableRule

if TYPE_CHECKING:
    from pathlib import Path

_SEEDED = {"id": "a", "origin": "seeded", "state": "absent"}
_TEXT = {"id": "b", "origin": "text", "state": "implemented"}


def test_a_limitation_row_links_its_limitation() -> None:
    """The row of a CCNL limitation takes its variant as id and links it."""
    ccnl = load_ccnl("turismo-federalberghi")
    variant = "balneari_reduction_hours"
    limitation = next(lim for lim in ccnl.limitations if lim.variant == variant)

    row = generate.limitation_row(limitation)

    assert row["id"] == variant
    assert row["remediation"] == limitation.remediation
    assert row["links"] == {"limitations": [limitation.id]}
    assert row["origin"] == "seeded"


def test_an_engine_limitation_row_takes_the_engine_id() -> None:
    """An engine limitation is named by its id, not by its variant."""
    engine = {lim.id: lim for lim in load_engine_limitations()}

    row = generate.limitation_row(engine["sickness_inps_daily_base"])

    assert row["id"] == "sickness_inps_daily_base"
    assert row["remediation"] == engine["sickness_inps_daily_base"].remediation


def test_a_weak_rule_row_links_its_rule() -> None:
    """A missing rule is absent, an assumed one unverified."""
    missing = PayableRule(
        "agreement/x.json", "parameters.accrual_rule", ("tfr",), "missing"
    )
    assumed = PayableRule("sector/2027/industria.json", "tfr", ("tfr",), "assumed")

    assert generate.rule_row(missing) | {"links": None} == {
        "id": "rule_parameters_accrual_rule",
        "institute": "tfr",
        "variant": "all",
        "rule": "agreement/x.json#parameters.accrual_rule",
        "calculation": "tfr",
        "state": "absent",
        "remediation": generate.WEAK_REMEDIATION,
        "origin": "seeded",
        "links": None,
    }
    assert generate.rule_row(assumed)["id"] == "rule_sector_2027_industria_tfr"
    assert generate.rule_row(assumed)["state"] == "unverified"


def test_a_long_rule_path_keeps_a_digest() -> None:
    """Ids stay within 64 characters and distinct."""
    long = PayableRule(
        "agreement/x.json", "levels[" + "x" * 80 + "]", ("base_salary",), "assumed"
    )
    other = PayableRule(
        "agreement/x.json", "levels[" + "x" * 81 + "]", ("base_salary",), "assumed"
    )

    assert len(generate.rule_row_id(long)) == 64
    assert generate.rule_row_id(long) != generate.rule_row_id(other)


def test_merge_keeps_text_rows_and_rebuilds_seeded_ones() -> None:
    """A text row replaces a seeded row of the same id; old seeded rows go."""
    existing = {"requirements": [_SEEDED, _TEXT]}
    fresh = [{"id": "b", "origin": "seeded"}, {"id": "c", "origin": "seeded"}]

    merged = generate.merge(existing, "x", fresh)

    assert merged["requirements"] == [_TEXT, {"id": "c", "origin": "seeded"}]


def test_merge_rejects_two_seeded_rows_with_one_id() -> None:
    """Two limitations of one CCNL must not collapse into one row."""
    with pytest.raises(ValueError, match="share an id"):
        generate.merge(None, "x", [{"id": "a"}, {"id": "a"}])


def test_residual_and_future_limitations_seed_no_row() -> None:
    """A declared residual and a future limitation are not open work."""
    engine = load_engine_limitations()
    future = [lim for lim in engine if lim.awaited_on(report._today())]
    residual = engine[0].model_copy(
        update={
            "status": LimitationStatus.UNSOURCED,
            "searched": (
                SearchedDocument(url="https://x.it/a.pdf", sha256="d" * 64, title="a"),
            ),
        }
    )

    assert future
    assert generate._open([*future, residual]) == []


def test_every_weak_rule_and_open_limitation_has_a_row() -> None:
    """The census reconciles all the weak evidence of the bundle.

    The limitations of the unpublished year are future data, not open work;
    the gap behind a ``refused`` row is a declared residual.
    """
    files = generate.build()
    censuses = [Census.model_validate(json.loads(text)) for text in files.values()]
    linked_rules = {
        r for c in censuses for row in c.requirements for r in row.links.rules
    }
    linked = {
        i
        for c in censuses
        for row in c.requirements
        if row.state is not RuleState.REFUSED
        for i in row.links.limitations
    }
    evidence = snapshot()
    covered = report.covered_rules(_ccnl_limitations())

    assert (
        linked_rules
        == {
            f"{file}#{path}"
            for file, paths in evidence.weak_rules.items()
            for path in paths
        }
        - covered
    )
    opened = {i for ids in evidence.open_limitations.values() for i in ids}
    awaiting = {
        lim.id
        for lim in (*load_engine_limitations(), *_ccnl_limitations())
        if lim.awaited_on(report._today())
    }
    before = {
        lim.id
        for lim in (*load_engine_limitations(), *_ccnl_limitations())
        if report.before_window(lim)
    }
    assert linked == opened - awaiting - before
    assert all(row.remediation for c in censuses for row in c.requirements)


def test_the_bundled_census_is_up_to_date(tmp_path: Path) -> None:
    """``--check`` passes on the bundle and fails on an empty directory."""
    assert generate.main(["--check"]) == 0
    assert generate.main(["--check"], root=tmp_path) == 1
    assert generate.main([], root=tmp_path) == 0
    assert generate.main(["--check"], root=tmp_path) == 0


def _ccnl_limitations() -> list[ModelLimitation]:
    return [
        lim
        for summary in list_contracts()
        for lim in load_ccnl(summary.ccnl_id).limitations
    ]


def test_a_rule_a_residual_covers_seeds_no_row() -> None:
    """The missing clause a declared residual covers is not open work."""
    rule = PayableRule("agreement/x.json", "accrual_rule", ("base_salary",), "missing")
    residual = load_engine_limitations()[0].model_copy(
        update={
            "status": LimitationStatus.UNSOURCED,
            "searched": (
                SearchedDocument(url="https://x.it/a.pdf", sha256="e" * 64, title="a"),
            ),
            "covers": ("agreement/x.json#accrual_rule",),
        }
    )
    ccnl = SimpleNamespace(
        meta=SimpleNamespace(ccnl_id="x", territorial_family=None),
        limitations=(residual,),
    )

    assert generate.seeded_rows(ccnl, (), (rule,)) == []  # type: ignore[arg-type]
    bare = SimpleNamespace(
        meta=SimpleNamespace(ccnl_id="x", territorial_family=None), limitations=()
    )
    assert len(generate.seeded_rows(bare, (), (rule,))) == 1  # type: ignore[arg-type]


def test_the_weak_rules_of_a_family_table_go_to_its_ccnls() -> None:
    """A missing element of a provincial table seeds the CCNLs of its family."""
    rule = PayableRule(
        "territorial/edilizia-industria/roma.json",
        "elements[0:its]",
        ("territorial_supplement",),
        "missing",
    )
    reader = SimpleNamespace(
        meta=SimpleNamespace(ccnl_id="x", territorial_family="edilizia-industria"),
        limitations=(),
    )
    other = SimpleNamespace(
        meta=SimpleNamespace(ccnl_id="y", territorial_family=None), limitations=()
    )

    (row,) = generate.seeded_rows(reader, (), (rule,))  # type: ignore[arg-type]
    assert row["links"] == {"rules": [report.rule_id(rule)]}
    assert generate.seeded_rows(other, (), (rule,)) == []  # type: ignore[arg-type]
