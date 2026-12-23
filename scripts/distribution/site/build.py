"""Assemble the demo site: the pages, their scripts, the wheel and pdf.js.

``make demo`` and the Pages workflow both call it, so a file added to
``demo/`` reaches the published site with no list to keep in step.  Run
with::

    uv run python scripts/distribution/site/build.py \
        --wheels demo/release/packages \
        --pdfjs demo/release/node_modules/pdfjs-dist/build \
        --build local --out demo/release/site

``WHEEL_VERSION`` becomes the version of the wheel found and
``WHEEL_BUILD`` the name of the deploy, which keeps a cached script or
wheel of an earlier deploy from being reused.  ``lists.json`` holds the
lists of the forms, made here by ``app.py`` once and not by every visitor;
it needs the engine installed, so run the script with ``uv run``.
"""

from __future__ import annotations

import argparse
import re
import runpy
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Sequence

DEMO: Final = Path(__file__).resolve().parents[3] / "demo"
#: Files of ``demo/`` the site serves; ``smoke.mjs`` is a check, not a page.
_SERVED: Final = ("*.html", "*.js", "*.css", "*.py", "*.json", "*.pdf", "*.svg")
#: Suffixes the placeholders are replaced in.
_TEMPLATED: Final = frozenset({".html", ".js"})
_PDFJS: Final = ("pdf.min.mjs", "pdf.worker.min.mjs")
_WHEEL: Final = re.compile(r"ccnl_engine-(?P<version>[^-]+)-py3-none-any\.whl")
_BUILD: Final = re.compile(r"[A-Za-z0-9._-]+")


class SiteError(Exception):
    """The site cannot be assembled from the files given."""


def _wheel(directory: Path) -> tuple[Path, str]:
    """Return the only wheel of ``directory`` and its version.

    Returns:
        The path of the wheel and the version in its name.

    Raises:
        SiteError: When there is not exactly one wheel of the engine.
    """
    found = [
        (path, match["version"])
        for path in sorted(directory.glob("*.whl"))
        if (match := _WHEEL.fullmatch(path.name))
    ]
    if len(found) != 1:
        msg = f"{directory}: expected one ccnl_engine wheel, found {len(found)}"
        raise SiteError(msg)
    return found[0]


def assemble(wheels: Path, pdfjs: Path, build: str, out: Path) -> None:
    """Write the site to ``out``, replacing what an earlier run left there.

    Args:
        wheels: Directory with the wheel of the engine.
        pdfjs: ``build`` directory of the pdfjs-dist package.
        build: Name of the deploy, part of the address of every asset.
        out: Directory of the site.

    Raises:
        SiteError: When an input is missing or ``build`` cannot sit in a URL.
    """
    if not _BUILD.fullmatch(build):
        msg = f"build name {build!r}: only letters, digits, '.', '_' and '-'"
        raise SiteError(msg)
    wheel, version = _wheel(wheels)
    missing = [name for name in _PDFJS if not (pdfjs / name).is_file()]
    if missing:
        msg = f"{pdfjs}: missing {', '.join(missing)}"
        raise SiteError(msg)

    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for source in sorted(path for glob in _SERVED for path in DEMO.glob(glob)):
        if source.suffix not in _TEMPLATED:
            shutil.copyfile(source, out / source.name)
            continue
        text = source.read_text(encoding="utf-8")
        text = text.replace("WHEEL_VERSION", version).replace("WHEEL_BUILD", build)
        (out / source.name).write_text(text, encoding="utf-8")
    lists: str = runpy.run_path(str(DEMO / "app.py"))["lists"]()
    (out / "lists.json").write_text(lists, encoding="utf-8")
    shutil.copytree(DEMO / "localization", out / "i18n")
    for source, target in (
        (wheel, out / "wheels" / build / wheel.name),
        *((pdfjs / name, out / "vendor" / "pdfjs" / name) for name in _PDFJS),
    ):
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def main(argv: Sequence[str] | None = None) -> None:
    """Assemble the site from the command line.

    Args:
        argv: Arguments, those of the process when omitted.
    """
    parser = argparse.ArgumentParser(description="Assemble the demo site.")
    parser.add_argument("--wheels", type=Path, required=True)
    parser.add_argument("--pdfjs", type=Path, required=True)
    parser.add_argument("--build", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        assemble(args.wheels, args.pdfjs, args.build, args.out)
    except SiteError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
