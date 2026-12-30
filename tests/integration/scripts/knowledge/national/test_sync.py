"""One update of a national tax block reaches every sector file of its year."""

from __future__ import annotations

import json
import shutil
from typing import TYPE_CHECKING

from italian_payroll_engine.provenance.ruleset.models import source_hash
from scripts.knowledge.national.sync import NATIONAL_BLOCKS, SECTOR_DIR, SOURCE, main

if TYPE_CHECKING:
    from pathlib import Path


def test_the_bundled_copies_match_their_source() -> None:
    """Every sector file of every year carries the blocks of industria."""
    assert main(["--check"]) == 0


def test_a_change_to_the_source_reaches_every_sector(tmp_path: Path) -> None:
    """A new top bracket in industria: --check fails, a sync copies it."""
    year = tmp_path / "2026"
    year.mkdir()
    for name in (SOURCE, "terziario.json"):
        shutil.copy(SECTOR_DIR / "2026" / name, year / name)
    source = json.loads((year / SOURCE).read_text(encoding="utf-8"))
    source["irpef_brackets"][-1]["rate"] = "0.44"
    (year / SOURCE).write_text(json.dumps(source, indent=2), encoding="utf-8")

    assert main(["--check"], root=tmp_path) == 1
    assert main([], root=tmp_path) == 0
    assert main(["--check"], root=tmp_path) == 0
    synced = json.loads((year / "terziario.json").read_text(encoding="utf-8"))
    assert synced["irpef_brackets"] == source["irpef_brackets"]
    assert synced["sector"] != source["sector"]
    assert synced["ruleset"]["source_hash"] == source_hash(synced)
    assert main(["--check", "--year", "2027"], root=tmp_path) == 0


def test_the_tfr_stays_per_sector_in_six_variants() -> None:
    """Not a national block: the public sector now has its own TFR-only rate."""
    for year in ("2026", "2027"):
        groups: dict[str, list[str]] = {}
        for path in sorted((SECTOR_DIR / year).glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            groups.setdefault(json.dumps(data["tfr"], sort_keys=True), []).append(
                path.stem
            )
        assert "tfr" not in NATIONAL_BLOCKS
        assert sorted(groups.values()) == [
            ["agricoltura"],
            [
                "artigianato",
                "credito",
                "enti-pubblici-economici",
                "spettacolo",
                "terziario",
            ],
            ["edilizia"],
            ["industria"],
            ["lavoro-domestico"],
            ["pubblica-amministrazione"],
        ]
