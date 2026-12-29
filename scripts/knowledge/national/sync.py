"""Copy the national tax blocks of a year into every sector file of that year.

IRPEF brackets, trattamento integrativo, ulteriore detrazione, the
sterilizzazione of the deductions and the complementary pension cap are
national: the same law sets them for every sector.  The ten files of
``knowledge/sector/<year>/`` each carry a copy (the loader reads one file per
sector), so one legislative change would need ten edits.  The copy of
``industria.json`` is the source: edit it, run this script, and every other
sector file of the year takes the same blocks, with its ``source_hash``
recomputed.  ``--check`` fails while a copy differs from the source.

The TFR block is not national: four variants exist (contribution rates and
Fondo di garanzia of each sector) and stay per sector.

Usage::

    uv run python scripts/knowledge/national/sync.py [--year 2026] [--check]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Final

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from italian_payroll_engine.provenance.ruleset.models import source_hash

__all__ = ["NATIONAL_BLOCKS", "SOURCE", "main", "stale"]

SECTOR_DIR: Final = (
    Path(__file__).resolve().parents[3]
    / "src"
    / "italian_payroll_engine"
    / "knowledge"
    / "sector"
)
#: The sector file whose blocks are the source of the others.
SOURCE: Final = "industria.json"
#: The blocks the same law sets for every sector.
NATIONAL_BLOCKS: Final = (
    "irpef_brackets",
    "irpef_brackets_provenance",
    "trattamento_integrativo",
    "ulteriore_detrazione",
    "sterilizzazione_detrazioni",
    "complementary_pension",
)


def _read(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def _synced(source: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    """Return ``target`` with the national blocks of ``source``, rehashed.

    Returns:
        A new payload, keys in the order of ``target``.
    """
    updated = {
        key: source[key] if key in NATIONAL_BLOCKS and key in source else value
        for key, value in target.items()
    }
    updated["ruleset"] = {**updated["ruleset"]}
    updated["ruleset"]["source_hash"] = source_hash(updated)
    return updated


def stale(year_dir: Path) -> dict[Path, dict[str, Any]]:
    """Return the sector files of a year whose national blocks differ.

    Returns:
        The payload each stale file should hold, by path.
    """
    source = _read(year_dir / SOURCE)
    found: dict[Path, dict[str, Any]] = {}
    for path in sorted(year_dir.glob("*.json")):
        if path.name == SOURCE:
            continue
        target = _read(path)
        synced = _synced(source, target)
        if synced != target:
            found[path] = synced
    return found


def main(argv: list[str] | None = None, root: Path = SECTOR_DIR) -> int:
    """Sync the national blocks, or check them with ``--check``.

    Returns:
        0 when every copy matches its source (or was rewritten), 1 when
        ``--check`` finds a stale copy.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--year", type=int, default=None)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    years = sorted(p for p in root.iterdir() if p.is_dir() and (p / SOURCE).exists())
    if args.year is not None:
        years = [p for p in years if p.name == str(args.year)]
    failed = False
    for year_dir in years:
        for path, payload in stale(year_dir).items():
            if args.check:
                print(f"{path.relative_to(root)}: national blocks differ from {SOURCE}")
                failed = True
                continue
            path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            print(f"synced {path.relative_to(root)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
