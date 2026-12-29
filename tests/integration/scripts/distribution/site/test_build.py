"""The demo site as assembled: every local asset a page names is served.

The Pages workflow runs on main only, so a file left out of the site would
pass every check of a pull request and break the published demo.
"""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog import supported_tax_years
from italian_payroll_engine.catalog.loaders import list_contracts
from scripts.distribution.site.build import DEMO, SiteError, assemble, main
from tests.integration.scripts.distribution.site.test_runtime import write_runtime

if TYPE_CHECKING:
    from pathlib import Path

_WHEEL = "italian_payroll_engine-9.8.7-py3-none-any.whl"
_SANS = "@fontsource-variable/ibm-plex-sans"
_MONO = "@fontsource/ibm-plex-mono"
_PACKAGED = (
    "pdfjs-dist/build/pdf.min.mjs",
    "pdfjs-dist/build/pdf.worker.min.mjs",
    "pdfjs-dist/LICENSE",
    "daisyui/daisyui.css",
    "daisyui/LICENSE",
    f"{_SANS}/files/ibm-plex-sans-latin-wght-normal.woff2",
    f"{_SANS}/files/ibm-plex-sans-latin-wght-italic.woff2",
    f"{_SANS}/LICENSE",
    f"{_MONO}/files/ibm-plex-mono-latin-400-normal.woff2",
    f"{_MONO}/files/ibm-plex-mono-latin-500-normal.woff2",
    f"{_MONO}/LICENSE",
)


@pytest.fixture
def inputs(tmp_path: Path) -> tuple[Path, Path]:
    """Write a stand-in wheel and stand-in packages.

    Returns:
        The directory of the wheel and the ``node_modules`` one.
    """
    wheels = tmp_path / "packages"
    modules = tmp_path / "node_modules"
    wheels.mkdir()
    (wheels / _WHEEL).write_bytes(b"wheel")
    write_runtime(modules / "pyodide")
    for name in _PACKAGED:
        (modules / name).parent.mkdir(parents=True, exist_ok=True)
        (modules / name).write_text(name, encoding="utf-8")
    return wheels, modules


def test_every_local_asset_a_page_names_is_served(
    inputs: tuple[Path, Path], tmp_path: Path
) -> None:
    """Links, scripts, fetches and the wheel of the pages are in the site."""
    out = tmp_path / "site"
    assemble(*inputs, "abc123", out)

    pages = sorted(out.glob("*.html"))
    assert {page.name for page in pages} == {p.name for p in DEMO.glob("*.html")}
    named: set[str] = set()
    for source in [*pages, *out.glob("*.js")]:
        text = source.read_text(encoding="utf-8")
        assert "WHEEL_" not in text, source.name
        if source.suffix == ".html":
            named |= set(re.findall(r'(?:src|href)="(?!https?:|#|\.\./)([^"]+)"', text))
        else:
            named |= set(re.findall(r'"(\./[\w./-]+(?:\?build=\w+)?)"', text))
    style = (out / "style.css").read_text(encoding="utf-8")
    fonts = set(re.findall(r'url\("([^"]+)"\)', style))
    assert len(fonts) == 4
    named = {re.sub(r"[?#].*", "", name) for name in named | fonts}
    assert {"vendor/daisyui/daisyui.css", "vendor/pyodide/pyodide.js"} <= named
    assert (out / "vendor/pyodide/pydantic_core.whl").is_file()
    assert {"style.css", "./app.py", "./lists.json"} <= named
    assert f"./wheels/abc123/{_WHEEL}" in named
    for name in named - {"./"}:
        assert (out / name).is_file(), name
    assert {p.name for p in (out / "i18n").iterdir()} == {"it.json"}


def test_the_lists_of_the_forms_are_those_of_the_bundle(
    inputs: tuple[Path, Path], tmp_path: Path
) -> None:
    """The page offers every CCNL without reading the bundle in the browser."""
    out = tmp_path / "site"
    assemble(*inputs, "abc123", out)

    lists = json.loads((out / "lists.json").read_text(encoding="utf-8"))
    today = datetime.now(UTC).year
    assert lists["year"] == max(y for y in supported_tax_years() if y <= today)
    assert {(c["id"], c["name"], c["readiness"]) for c in lists["ccnls"]} == {
        (c.ccnl_id, c.name, str(c.readiness)) for c in list_contracts()
    }
    assert lists["regioni"]
    assert lists["comuni"]
    assert lists["provinces"]


def test_an_earlier_site_is_replaced(inputs: tuple[Path, Path], tmp_path: Path) -> None:
    """A page removed from the demo does not linger in the site."""
    out = tmp_path / "site"
    out.mkdir()
    (out / "old.html").write_text("old", encoding="utf-8")
    wheels, modules = inputs
    main([
        *("--wheels", str(wheels), "--modules", str(modules)),
        *("--build", "local", "--out", str(out)),
    ])
    assert not (out / "old.html").exists()
    assert (out / "index.html").is_file()


@pytest.mark.parametrize("wheels_found", [0, 2])
def test_exactly_one_wheel_is_needed(
    inputs: tuple[Path, Path], tmp_path: Path, wheels_found: int
) -> None:
    """No wheel or two: the page could not tell which one to load."""
    wheels, modules = inputs
    if wheels_found:
        (wheels / "italian_payroll_engine-1.0.0-py3-none-any.whl").write_bytes(b"old")
    else:
        (wheels / _WHEEL).unlink()
    with pytest.raises(SiteError, match=f"found {wheels_found}"):
        assemble(wheels, modules, "local", tmp_path / "site")


def test_a_missing_package_and_an_unsafe_build_name_are_refused(
    inputs: tuple[Path, Path], tmp_path: Path
) -> None:
    """Nothing is written, and the command line reports the reason."""
    wheels, modules = inputs
    out = tmp_path / "site"
    with pytest.raises(SiteError, match="build name"):
        assemble(wheels, modules, "../x", out)
    (modules / "daisyui" / "daisyui.css").unlink()
    with pytest.raises(SiteError, match=r"missing daisyui/daisyui\.css$"):
        assemble(wheels, modules, "local", out)
    with pytest.raises(SystemExit):
        main([
            *("--wheels", str(wheels), "--modules", str(modules)),
            *("--build", "local", "--out", str(out)),
        ])
    (modules / "pyodide" / "pyodide-lock.json").unlink()
    with pytest.raises(SiteError, match=r"pyodide-lock\.json: missing"):
        assemble(wheels, modules, "local", out)
    assert not out.exists()
