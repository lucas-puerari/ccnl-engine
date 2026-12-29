"""Generate the card and the technical register of every contract.

Run:
    uv run python scripts/documentation/contract_page/generate.py

Check for drift without writing (for CI)::

    uv run python scripts/documentation/contract_page/generate.py --check

``docs/contracts/<ccnl_id>.md`` is the card a worker reads, in Italian;
``docs/contracts/register/<ccnl_id>.md`` holds sources, reviews and limits.
The output depends only on the bundle and the committed usage examples, never
on the current date, so a committed page stays valid until its data change.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.documentation.contract_page.card import card_page
from scripts.documentation.contract_page.register import register_page

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "src" / "italian_payroll_engine" / "knowledge" / "agreement"
OUT_DIR = ROOT / "docs" / "contracts"


def expected_pages(data_dir: Path, root: Path) -> dict[str, str]:
    """Render the two pages of every CCNL JSON file in *data_dir*.

    Returns:
        Mapping of page path, relative to the contracts folder, to content.
    """
    pages: dict[str, str] = {}
    for path in sorted(data_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        pages[f"{path.stem}.md"] = card_page(data, path.stem)
        pages[f"register/{path.stem}.md"] = register_page(data, path.stem, root)
    return pages


def drifted_pages(pages: dict[str, str], out_dir: Path) -> list[str]:
    """Compare rendered pages with the committed ones without writing.

    Returns:
        Sorted names of pages that are missing or differ from *pages*.
    """
    drifted: list[str] = []
    for name, content in pages.items():
        page = out_dir / name
        if not page.exists() or page.read_text(encoding="utf-8") != content:
            drifted.append(name)
    return sorted(drifted)


def main(
    argv: list[str] | None = None,
    *,
    data_dir: Path = DATA_DIR,
    out_dir: Path = OUT_DIR,
    root: Path = ROOT,
) -> int:
    """Write every contract page, or check them for drift with ``--check``.

    Returns:
        Process exit code: 1 when ``--check`` finds a missing or stale page.
    """
    args = sys.argv[1:] if argv is None else argv
    pages = expected_pages(data_dir, root)
    if "--check" in args:
        drifted = drifted_pages(pages, out_dir)
        if drifted:
            print("Contract pages out of date:", file=sys.stderr)
            print("\n".join(f"  {name}" for name in drifted), file=sys.stderr)
            print(
                "Run: uv run python scripts/documentation/contract_page/generate.py",
                file=sys.stderr,
            )
            return 1
        print(f"OK: {len(pages)} contract pages are up to date.")
        return 0
    for name, content in pages.items():
        page = out_dir / name
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(content, encoding="utf-8")
    print(f"Generated {len(pages)} contract pages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
