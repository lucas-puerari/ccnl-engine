"""The demo pages, their scripts and their Italian strings stay consistent.

A script reads elements by id and strings by key: a missing one breaks its
page at runtime with no build error, as a removed ``inp-ot-weeks`` field once
did.  The examples are run through ``demo/app.py``, so that each one computes.
"""

from __future__ import annotations

import html
import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.catalog import RulesetReadiness
from italian_payroll_engine.provenance.source.models import SourceKind
from scripts.provenance.reference_case.check import AXES
from scripts.provenance.validation_packet.check import SCENARIOS

if TYPE_CHECKING:
    import types

_DEMO = Path(__file__).resolve().parents[4] / "demo"
_PAGES = {
    path.stem: path.read_text(encoding="utf-8") for path in sorted(_DEMO.glob("*.html"))
}
_HTML = _PAGES["simulator"]
_JS = "".join(
    (_DEMO / f"{name}.js").read_text(encoding="utf-8")
    for name in ("page", "engine", "simulator")
)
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
    """Return the source of the top-level function ``name`` of the simulator.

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
    """Return the EXAMPLES of simulator.js, parsed from their object literal.

    Returns:
        One ``{key, params}`` per example.
    """
    literal = _JS[_JS.index("const EXAMPLES = [") + len("const EXAMPLES = ") :]
    literal = literal[: literal.index("];") + 1]
    literal = re.sub(r"(\w+):", r'"\1":', literal)
    literal = re.sub(r",(\s*[}\]])", r"\1", literal)
    examples: list[dict[str, Any]] = json.loads(literal)
    return examples


def _scripts(page: str) -> str:
    """Return the source of the local scripts a page loads, in its order.

    Returns:
        The scripts one after the other, then those written in the page.
    """
    names = re.findall(r'<script src="([\w-]+\.js)\?', _PAGES[page])
    inline = re.findall(r"<script>(.*?)</script>", _PAGES[page], re.DOTALL)
    sources = [(_DEMO / name).read_text(encoding="utf-8") for name in names]
    return "\n".join([*sources, *inline])


@pytest.mark.parametrize("page", sorted(_PAGES))
def test_every_element_the_scripts_read_exists(page: str) -> None:
    """Each id a script of the page names is on that page, not on another."""
    script = _scripts(page)
    used = set(re.findall(r'(?:getElementById|show)\("([\w-]+)"', script))
    # The review of the payslip creates one input per field.
    created = _CREATED_IDS | {"ps-ccnl", "ps-level"}
    defined = set(re.findall(r'id="([\w-]+)"', _PAGES[page]))

    assert used
    assert used - created <= defined


def test_the_home_opens_every_demo_without_the_engine() -> None:
    """The home links the pages, with no ready-made case, and loads no Pyodide."""
    home = _PAGES["index"]

    assert "pyodide" not in home
    assert "engine.js" not in home
    assert set(re.findall(r'href="(\w+)\.html"', home)) == set(_PAGES) - {"index"}
    assert "example" not in home


def test_the_simulator_offers_every_ready_made_case() -> None:
    """Each case is a link that works before the engine, and a button after."""
    cards = re.findall(
        r'href="simulator\.html\?example=(\w+)" data-example="(\w+)"', _HTML
    )

    assert cards == [(ex["key"], ex["key"]) for ex in _examples()]
    contracts = {c.ccnl_id: c.name for c in PayrollEngine.bundled().list_contracts()}
    params = [ex["params"] for ex in _examples()]
    shown = [html.unescape(name) for name in re.findall(r'case-ccnl">([^<]+)', _HTML)]
    assert shown == [
        contracts[p["ccnl"]].removeprefix("CCNL ").replace(" — ", ", ") for p in params
    ]
    assert re.findall(r'case-level">([^<]+)', _HTML) == [p["level"] for p in params]
    assert "linkedExample()" in _JS


@pytest.mark.parametrize("page", sorted(_PAGES))
def test_the_markup_holds_the_italian_strings(page: str) -> None:
    """The text shown before the strings load is the one they give."""
    for key, text in re.findall(r'data-i18n="([\w.]+)"[^>]*>([^<]*)</', _PAGES[page]):
        assert html.unescape(text) == _LANGS["it"][key], key


def test_italian_is_the_only_string_file() -> None:
    """Every page starts in Italian and fetches only the Italian strings."""
    assert set(_LANGS) == {"it"}
    page = (_DEMO / "page.js").read_text(encoding="utf-8")
    assert 'fetch("./i18n/it.json?build=WHEEL_BUILD")' in page
    assert all('<html lang="it"' in markup for markup in _PAGES.values())
    assert all('id="lang-selector"' not in markup for markup in _PAGES.values())
    assert page.count('"it-IT"') == 4


def _gaps() -> set[str]:
    """Return the names renderTrust can give to what the engine does not know.

    Returns:
        The names of the GAPS table of simulator.js and its fallback.
    """
    table = _JS[_JS.index("const GAPS = [") :]
    table = table[: table.index("];")]
    named = set(re.findall(r', "(\w+)"\],', table))
    assert named
    return named | {"other"}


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
            for part in ("title", "work", "shows", "why")
        ),
        *(f"contract.{c}" for c in ("permanent", "fixed_term", "apprentice")),
        *(
            f"trust.tier.{r}"
            for r in [*(v.value for v in RulesetReadiness), "untracked"]
        ),
        *(f"sources.kind.{k.value}" for k in SourceKind),
        *(
            f"trace.label.{c}"
            for c in ("base_salary", "seniority", "allowance", "other", "gross")
        ),
        *(f"form.tier.{r.value}" for r in RulesetReadiness),
        *(f"trust.gap.{gap}" for gap in _gaps()),
        *(f"trust.total.{total}" for total in AXES),
    }


def test_every_string_the_pages_show_is_translated() -> None:
    """Static keys of pages and scripts and the keys built from values exist."""
    pages = "".join(_PAGES.values())
    static = (
        set(re.findall(r'data-i18n(?:-tip|-placeholder|-aria)?="([\w.]+)"', pages))
        | set(re.findall(r'\b(?:t|placeholderOption)\("([\w.]+)"', _JS))
        | set(
            re.findall(r'(?:setProgress\(\d+, |makeCombobox\([^)]*, )"([\w.]+)"\)', _JS)
        )
    )

    missing = (static | _dynamic_keys()) - set(_LANGS["it"])
    assert missing == set()


def test_no_untranslated_label_in_the_script() -> None:
    """User-facing text of the script goes through ``t``, not literals."""
    assert "FEATURE_LABELS" not in _JS
    assert "Simulation only" not in _JS
    assert not re.search(r'textContent = "[A-Za-z]', _JS)


def test_the_independent_comparisons_reach_the_page() -> None:
    """The demo reads demo/validation.json, which every build publishes."""
    view = json.loads((_DEMO / "validation.json").read_text(encoding="utf-8"))

    assert 'fetch("./validation.json' in _JS
    assert "renderTrust(r);" in _JS
    assert 'id="checks-section"' not in _HTML
    assert 'id="scope-section"' not in _HTML
    assert 'id="sources-section"' in _HTML
    assert "https://lucas-puerari.github.io/italian-payroll-engine/docs/trust/" in _HTML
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
    assert {f"form.tier.{r.value}" for r in RulesetReadiness} <= set(_LANGS["it"])


def test_the_info_of_the_ccnl_explains_the_symbols_a_line_each() -> None:
    """The legend sits in the info mark, whose text keeps its line breaks."""
    legend = _function("explainTiers")

    assert '"ccnl-tip"' in legend
    assert 'join("\\n")' in legend
    assert "explainTiers();" in _function("readySimulator")
    assert "white-space: pre-line" in (_DEMO / "style.css").read_text(encoding="utf-8")


def test_trust_panel_shows_blockers_and_external_coverage() -> None:
    """One panel shows payability, tier and external comparison scope."""
    body = _function("renderTrust")
    assert "b.code" in body
    assert "b.detail" in body
    assert "entry?.covered" in body
    assert "entry.uncovered" in body
    assert "{compared}" in _LANGS["it"]["trust.compared"]
    assert "{notCompared}" in _LANGS["it"]["trust.compared"]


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
    assert "{contract}" in _LANGS["it"]["error.unsupported_contract"]


def test_the_page_names_both_versions_and_a_per_deploy_wheel() -> None:
    """The scenario shows engine and data versions; a deploy never reuses a wheel."""
    assert "r.engine_version" in _JS
    assert "r.bundle_version" in _JS
    assert "./wheels/WHEEL_BUILD/" in _JS
    assert "./app.py?build=WHEEL_BUILD" in _JS
    assert {"{engine}", "{bundle}"} <= set(
        re.findall(r"\{\w+\}", _LANGS["it"]["results.engine"])
    )


def test_no_page_asks_a_file_from_another_site() -> None:
    """Fonts, styles and the Python runtime come from the site of the demo."""
    style = (_DEMO / "style.css").read_text(encoding="utf-8")
    assert not re.search(r"@import|url\([\"']?(?:https?:)?//", style)
    for name, page in _PAGES.items():
        tags = re.findall(
            r"<(?:script|link)[^>]*(?:src|href)=\"(?:https?:)?//[^>]*>", page
        )
        assert tags == [], name
        assert ("vendor/pyodide/pyodide.js" in page) == (name != "index")


def test_the_documentation_asks_no_font_from_google() -> None:
    """The reader's address goes to the host of the site, not to a font server."""
    settings = (_DEMO.parent / "zensical.toml").read_text(encoding="utf-8")

    assert tomllib.loads(settings)["theme"]["font"] is False


def test_the_notices_say_who_receives_the_address() -> None:
    """No page claims to collect nothing: its hosts receive the IP address."""
    notices = [
        text
        for key, text in _LANGS["it"].items()
        if key.startswith("footer.privacy.") and key != "footer.privacy.page"
    ]

    assert len(notices) == 3
    assert (_DEMO.parent / "docs" / "privacy.md").is_file()
    assert all('href="../docs/privacy/"' in page for page in _PAGES.values())
    assert all("IP" in notice for notice in notices)


def test_a_wrong_amount_is_reported_without_a_payslip() -> None:
    """The form has one-line fields only, and the link fills the known facts."""
    form = (_DEMO.parent / ".github/ISSUE_TEMPLATE/wrong-amount.yml").read_text(
        encoding="utf-8"
    )
    link = _function("linkReport")

    assert set(re.findall(r"- type: (\w+)", form)) == {"markdown", "input", "dropdown"}
    fields = set(re.findall(r"id: (\w+)", form))
    filled = set(re.findall(r"(\w+): (?:name|level|String|\[)", link))
    assert filled == {"ccnl", "level", "period", "details"}
    assert filled <= fields
    assert 'template: "wrong-amount.yml"' in link
    for page in ("simulator", "payslip"):
        assert "linkReport(" in _scripts(page).replace("function linkReport(", "")
        assert _PAGES[page].count('id="report-link"') == 1
    assert "_reading" not in link
    footer = "issues/new?template=wrong-amount.yml"
    assert all(footer in page for page in _PAGES.values())


def test_the_year_is_shown_month_by_month() -> None:
    """Every run of the year has a row, with an Italian label."""
    assert "renderMonths(r)" in _JS
    assert 'id="months-body"' in _HTML
    assert {f"months.kind.{k}" for k in ("regular", "thirteenth", "fourteenth")} <= set(
        _LANGS["it"]
    )


def test_the_simulator_starts_with_no_fact_of_a_worker() -> None:
    """The ready-made cases stay out of the form, which assumes no fact."""
    page = (_DEMO / "simulator.html").read_text(encoding="utf-8")

    for field in ("inp-employees", "inp-apprentice-months", "inp-seniority"):
        (tag,) = re.findall(rf'<input[^>]*id="{field}"[^>]*>', page)
        assert " value=" not in tag, field
        assert "data-i18n-placeholder=" in tag, field
    form = page[page.index('id="form-card"') : page.index('id="results-empty"')]
    assert "example" not in form


def test_the_strings_are_loaded_before_a_page_is_prepared() -> None:
    """The search fields of the simulator take their placeholder from them."""
    start = _JS[_JS.index("async function startTool(") :]

    assert start.index("await startPage()") < start.index("prepare();")
