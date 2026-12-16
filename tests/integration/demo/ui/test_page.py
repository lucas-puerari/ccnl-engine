"""The demo page, its script and its two languages stay consistent.

The script reads elements by id and strings by key: a missing one breaks the
page at runtime with no build error, as a removed ``inp-ot-weeks`` field once
did.  The examples are run through ``demo/app.py``, so that each one computes.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from ccnl_engine.catalog import RulesetReadiness
from ccnl_engine.provenance.source.models import SourceKind
from scripts.provenance.reference_case.check import AXES
from scripts.provenance.validation_packet.check import SCENARIOS

if TYPE_CHECKING:
    import types

_DEMO = Path(__file__).resolve().parents[4] / "demo"
_HTML = (_DEMO / "index.html").read_text(encoding="utf-8")
_JS = (_DEMO / "ui.js").read_text(encoding="utf-8")
_LANGS = {
    path.stem: json.loads(path.read_text(encoding="utf-8"))
    for path in sorted((_DEMO / "localization").glob("*.json"))
}
#: Ids the script creates: the visible input of each combobox.
_CREATED_IDS = {
    "sel-ccnl-input",
    "sel-regione-input",
    "sel-comune-input",
}


def _function(name: str) -> str:
    """Return the source of the top-level function ``name`` of ui.js.

    Returns:
        From ``function name(`` to its matching closing brace.

    Raises:
        AssertionError: When the function has no closing brace.
    """
    start = _JS.index(f"function {name}(")
    depth = 0
    for index in range(_JS.index("{", start), len(_JS)):
        depth += {"{": 1, "}": -1}.get(_JS[index], 0)
        if depth == 0:
            return _JS[start : index + 1]
    raise AssertionError(name)  # pragma: no cover


def _examples() -> list[dict[str, Any]]:
    """Return the EXAMPLES of ui.js, parsed from their object literal.

    Returns:
        One ``{key, params}`` per example.
    """
    literal = _JS[_JS.index("const EXAMPLES = [") + len("const EXAMPLES = ") :]
    literal = literal[: literal.index("];") + 1]
    literal = re.sub(r"(\w+):", r'"\1":', literal)
    literal = re.sub(r",(\s*[}\]])", r"\1", literal)
    examples: list[dict[str, Any]] = json.loads(literal)
    return examples


def test_every_element_the_script_reads_exists() -> None:
    """Each ``getElementById`` names an id of the page."""
    used = set(re.findall(r'getElementById\("([\w-]+)"\)', _JS))
    defined = set(re.findall(r'id="([\w-]+)"', _HTML)) | _CREATED_IDS

    assert used
    assert used <= defined


def test_both_languages_have_the_same_keys() -> None:
    """Italian and English translate the same strings."""
    assert set(_LANGS) == {"it", "en"}
    assert set(_LANGS["it"]) == set(_LANGS["en"])


def _dynamic_keys() -> set[str]:
    """Return the keys the script builds from values.

    Returns:
        The keys of examples, contract types, readiness, confidence, source
        kinds, trace categories and omission topics.
    """
    return {
        *(
            f"example.{ex['key']}.{part}"
            for ex in _examples()
            for part in ("title", "sub", "why")
        ),
        *(f"contract.{c}" for c in ("permanent", "fixed_term", "apprentice")),
        *(
            f"trust.tier.{r}"
            for r in [*(v.value for v in RulesetReadiness), "untracked"]
        ),
        *(f"sources.kind.{k.value}" for k in SourceKind),
        *(
            f"trace.{part}.{c}"
            for part in ("cat", "label")
            for c in ("base_salary", "seniority", "allowance", "gross")
        ),
        *(f"trust.total.{total}" for total in AXES),
    }


@pytest.mark.parametrize("lang", sorted(_LANGS))
def test_every_string_the_page_shows_is_translated(lang: str) -> None:
    """Static keys of page and script and the keys built from values exist."""
    static = (
        set(re.findall(r'data-i18n(?:-tip|-placeholder|-aria)?="([\w.]+)"', _HTML))
        | set(re.findall(r'\bt\("([\w.]+)"', _JS))
        | set(
            re.findall(r'(?:setProgress\(\d+, |makeCombobox\([^)]*, )"([\w.]+)"\)', _JS)
        )
    )

    missing = (static | _dynamic_keys()) - set(_LANGS[lang])
    assert missing == set()


def test_no_untranslated_label_in_the_script() -> None:
    """User-facing text of the script goes through ``t``, not literals."""
    assert "FEATURE_LABELS" not in _JS
    assert "Simulation only" not in _JS
    assert not re.search(r'textContent = "[A-Za-z]', _JS)


def test_the_independent_comparisons_reach_the_page() -> None:
    """The demo reads demo/validation.json, which every build publishes."""
    view = json.loads((_DEMO / "validation.json").read_text(encoding="utf-8"))
    pages = (_DEMO.parent / ".github" / "workflows" / "pages.yml").read_text(
        encoding="utf-8"
    )

    assert 'fetch("./validation.json' in _JS
    assert "renderTrust(r);" in _JS
    assert 'id="checks-section"' not in _HTML
    assert 'id="scope-section"' not in _HTML
    assert 'id="sources-section"' in _HTML
    assert "https://lucas-puerari.github.io/ccnl-engine/docs/trust/" in _HTML
    assert "demo/validation.json" in pages
    assert set(view["totals"]) == set(AXES)
    assert {
        s["scenario"] for c in view["ccnl"].values() for s in c["scenarios"]
    } <= set(SCENARIOS)


@pytest.fixture(scope="module")
def demo_app() -> types.ModuleType:
    """Load demo/app.py without adding demo/ to sys.path permanently.

    Returns:
        The loaded demo app module.
    """
    spec = importlib.util.spec_from_file_location("_test_demo_ui_app", _DEMO / "app.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["_test_demo_ui_app"] = module
    spec.loader.exec_module(module)
    return module


def test_downloadable_comparison_and_missing_fact(demo_app: types.ModuleType) -> None:
    """The browser loads the quickstart files; missing facts stop the comparison."""
    case = _DEMO.parent / "docs" / "examples" / "compare-case"
    request = (case / "request.json").read_text(encoding="utf-8")
    provider = (case / "provider.json").read_text(encoding="utf-8")
    shown = json.loads(demo_app.compare_case(request, provider))
    assert shown["payable"] is True
    assert shown["differences"]
    assert any(not row["within_tolerance"] for row in shown["differences"])
    assert all(row["decisions"] for row in shown["differences"])
    stopped = json.loads(demo_app.compare_case(request, provider, True))
    assert stopped["payable"] is False
    assert stopped["differences"] == []
    assert {b["detail"] for b in stopped["blockers"]} >= {"current_year"}
    assert 'id="example-compare"' not in _HTML
    assert "compare_case" not in _JS


def test_the_four_examples_compute(demo_app: types.ModuleType) -> None:
    """Each example runs, states its seniority and names a different case."""
    examples = _examples()

    assert [ex["key"] for ex in examples] == [
        "full_time",
        "part_time",
        "apprentice",
        "domestic",
    ]
    for ex in examples:
        result = json.loads(demo_app.compute_salary(json.dumps(ex["params"])))
        assert "error" not in result, (ex["key"], result)
        assert "seniority_months" in ex["params"]
    assert examples[0]["params"]["ccnl"] == "metalmeccanico-federmeccanica"


def test_an_example_resets_the_fields_its_level_decides() -> None:
    """M33: the category and sub-sector follow the example, not the case before.

    A programmatic level fires no change event, so ``fillForm`` sets the
    category of the example before the level refreshes it.
    """
    body = _function("fillForm")

    level = body.index("levelSel.value = p.level")
    category = body.index('getElementById("sel-category").value = p.category ?? ""')
    refresh = body.index("refreshCategory(levelSel.value)")
    assert level < category < refresh
    assert "refreshSubsectors(levelSel.value)" in body


def test_do_compute_catches_pyodide_errors() -> None:
    """An exception from the Python bridge becomes an error result."""
    body = _function("doCompute")

    assert "try {" in body
    assert "catch" in body


def test_readiness_shows_in_the_picker() -> None:
    """A tier is visible before calculating."""
    assert "TIER_SYMBOL[c.readiness]" in _JS
    assert 'id="compare"' not in _HTML
    for strings in _LANGS.values():
        assert "form.ccnl.tiers" in strings


def test_trust_panel_shows_blockers_and_external_coverage() -> None:
    """One panel shows payability, tier and external comparison scope."""
    body = _function("renderTrust")
    assert "b.code" in body
    assert "b.detail" in body
    assert "entry?.covered" in body
    assert "entry.uncovered" in body
    for strings in _LANGS.values():
        assert "{compared}" in strings["trust.compared"]
        assert "{notCompared}" in strings["trust.compared"]


def test_unsupported_contract_uses_localized_error(demo_app: types.ModuleType) -> None:
    """The engine returns a stable code, not untranslated Python copy."""
    result = json.loads(
        demo_app.compute_salary(
            json.dumps({
                "ccnl": "metalmeccanico-federmeccanica",
                "level": "C1",
                "contract": "unknown",
            })
        )
    )
    assert result == {"error_code": "unsupported_contract"}
    assert "error.${r.error_code}" in _JS
    for strings in _LANGS.values():
        assert "{contract}" in strings["error.unsupported_contract"]


def test_the_page_names_both_versions_and_a_per_deploy_wheel() -> None:
    """The scenario shows engine and data versions; a deploy never reuses a wheel."""
    assert "r.engine_version" in _JS
    assert "r.bundle_version" in _JS
    assert "./wheels/WHEEL_BUILD/" in _JS
    assert "./app.py?build=WHEEL_BUILD" in _JS
    for strings in _LANGS.values():
        assert {"{engine}", "{bundle}"} <= set(
            re.findall(r"\{\w+\}", strings["results.engine"])
        )


def test_every_cdn_asset_is_pinned_with_integrity() -> None:
    """An exact version and a sha384 for every script and stylesheet of a CDN."""
    tags = re.findall(r"<(?:script|link)[^>]*cdn\.jsdelivr\.net[^>]*>", _HTML)
    assert tags
    for tag in tags:
        assert 'integrity="sha384-' in tag, tag
        assert "@5/" not in tag, tag


def test_the_year_is_shown_month_by_month() -> None:
    """Every run of the year has a row, with a label in each language."""
    assert "renderMonths(r)" in _JS
    assert 'id="months-body"' in _HTML
    for strings in _LANGS.values():
        assert {
            f"months.kind.{k}" for k in ("regular", "thirteenth", "fourteenth")
        } <= (strings.keys())
