"""Regenerate the two lists of contracts from the knowledge-base JSON files.

``docs/contracts/index.md`` is for readers, ``register/index.md`` for
whoever maintains the data.

Run with::

    uv run python scripts/documentation/coverage_matrix/generate.py

Check for drift without writing (for CI)::

    uv run python scripts/documentation/coverage_matrix/generate.py --check

Or via Make::

    make generate
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.documentation.coverage.listing import render_contracts_index
from scripts.documentation.coverage.loaders import (
    build_coverage_report,
    latest_catalog_year,
    render_register_index,
)

_DATE_LINE_RE = re.compile(r"<!-- generated: \d{4}-\d{2}-\d{2} -->\n?")


def _strip_date(text: str) -> str:
    return _DATE_LINE_RE.sub("", text)


check_mode = "--check" in sys.argv
year = latest_catalog_year()
report = build_coverage_report(year)
contracts = Path(__file__).resolve().parents[3] / "docs" / "contracts"
pages = {
    contracts / "index.md": render_contracts_index(report),
    contracts / "register" / "index.md": render_register_index(report, year),
}

if check_mode:
    stale = [
        path
        for path, text in pages.items()
        if not path.exists()
        or _strip_date(text) != _strip_date(path.read_text(encoding="utf-8"))
    ]
    if stale:
        for path in stale:
            print(f"{path} is out of date.", file=sys.stderr)
        print(
            "Run: uv run python scripts/documentation/coverage_matrix/generate.py",
            file=sys.stderr,
        )
        print("and commit the result.", file=sys.stderr)
        sys.exit(1)
    print(f"OK: both contract lists are up to date ({len(report.ccnl_rows)} CCNL).")
else:
    for path, text in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"Written {path} ({len(report.ccnl_rows)} CCNL)")
