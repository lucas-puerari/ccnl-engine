"""Regenerate docs/trust/review-plan.md: the CCNLs still to review, by group.

The CCNLs of one tax sector share its INPS and tax rules, so a group is a
sector: verifying the shared rules once covers every CCNL of the group, and
one CCNL reviewed in full anchors the group before rules derived from the
same source are promoted for the others.  Groups are ordered by the workers
they cover, then by their weak rules; within a group the CCNLs follow the
same order.  A CCNL whose main source is an aggregator (a paid or unofficial
table service) is listed as such: its rules are the first to re-source.

Run with::

    uv run python scripts/documentation/review_plan/generate.py

Check for drift without writing (for CI)::

    uv run python scripts/documentation/review_plan/generate.py --check
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.documentation.workers.rules import workers
from scripts.provenance.rules import KNOWLEDGE_DIR, inventory

ROOT = Path(__file__).resolve().parents[3]
PAGE = ROOT / "docs" / "trust" / "review-plan.md"
#: The CCNLs of the first review round (TODO P1), the anchor of their group.
FIRST_ROUND = frozenset({
    "metalmeccanico-federmeccanica",
    "commercio-confcommercio",
    "edilizia-ance",
    "operai-agricoli-florovivaisti",
    "funzioni-centrali-aran",
    "lavoro-domestico-non-convivente",
    "bancari-abi",
    "logistica-trasporto-confetra",
    "sanita-privata-aiop-aris",
    "metalmeccanico-artigianato",
})
#: Hosts of table services that are neither a contracting party nor an
#: official body.
AGGREGATORS = frozenset({
    "contratticcnl.it",
    "direzionelavoro.it",
    "dottrinalavoro.it",
    "ilccnl.it",
    "kitech.it",
    "lavoro-economia.it",
    "lawinsider.com",
    "leggeinchiaro.it",
    "lexplain.it",
    "consulenza.it",
    "mysolution.it",
    "wolterskluwer.it",
})


@dataclass(frozen=True)
class Agreement:
    """One CCNL of the plan.

    Attributes:
        slug: File name without extension.
        sector: Tax sector.
        workers: Estimated workers covered, 0 when not stated.
        readiness: Readiness tier, ``draft`` when not stated.
        review_due: Next review date, ``None`` when not set.
        owner: Who monitors the CCNL, ``None`` when not set.
        aggregator: Whether the main source is an aggregator.
        weak: Payable rules ``assumed`` or ``missing``.
        derived: Payable rules ``derived``.
        verified: Payable rules ``verified``.
    """

    slug: str
    sector: str
    workers: int
    readiness: str
    review_due: str | None
    owner: str | None
    aggregator: bool
    weak: int
    derived: int
    verified: int


def _host(data: dict[str, Any]) -> str:
    sources = data["meta"].get("sources") or []
    if not sources:
        return ""
    host = urlparse(str(sources[0]["url"])).netloc.lower()
    return host.removeprefix("www.")


def agreements() -> list[Agreement]:
    """Return every bundled CCNL with its rule counts.

    Returns:
        The agreements, in file order.
    """
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for rule in inventory():
        if rule.file.startswith("agreement/") and rule.status is not None:
            counts[Path(rule.file).stem][rule.status] += 1
    result = []
    for path in sorted((KNOWLEDGE_DIR / "agreement").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        verification = data.get("verification") or {}
        tally = counts[path.stem]
        result.append(
            Agreement(
                slug=path.stem,
                sector=data["meta"]["tax_sector"],
                workers=workers(data["meta"].get("workers_estimate")),
                readiness=verification.get("readiness", "draft"),
                review_due=verification.get("review_due"),
                owner=verification.get("owner"),
                aggregator=_host(data) in AGGREGATORS,
                weak=tally["assumed"] + tally["missing"],
                derived=tally["derived"],
                verified=tally["verified"],
            )
        )
    return result


_SCRIPT = "scripts/documentation/review_plan/generate.py"
_GROUP_HEADER = (
    "| Gruppo | CCNL | Lavoratori | Regole deboli | Derivate | Verificate "
    "| Aggregatore | Riferimento |"
)
_CCNL_HEADER = (
    "| CCNL | Lavoratori | Stato della verifica | Regole deboli "
    "| Derivate | Verificate | Fonte | Responsabile | Prossimo controllo |"
)


def _order(agreement: Agreement) -> tuple[int, int, str]:
    return (-agreement.workers, -agreement.weak, agreement.slug)


def _thousands(value: int) -> str:
    return f"{value:,}".replace(",", " ") if value else "nessuno"


def build_page(items: list[Agreement]) -> str:
    """Render the review plan.

    Returns:
        The Markdown page.
    """
    groups: dict[str, list[Agreement]] = defaultdict(list)
    for item in items:
        groups[item.sector].append(item)
    ordered = sorted(
        groups.items(),
        key=lambda kv: (
            -sum(a.workers for a in kv[1]),
            -sum(a.weak for a in kv[1]),
            kv[0],
        ),
    )
    lines = [
        f"<!-- auto-generated; run: uv run python {_SCRIPT} -->",
        "",
        "# Piano dei controlli { #review-plan }",
        "",
        (
            "I CCNL sono divisi per settore fiscale perché condividono le regole "
            "INPS e fiscali. Un primo contratto fa da riferimento al controllo "
            "del gruppo. Prima di promuovere le regole tratte dalla stessa fonte "
            "per un altro contratto, occorre controllare per intero un altro "
            "contratto del gruppo. Gruppi e contratti seguono il numero di "
            "lavoratori coperti, poi le regole deboli. I numeri dei lavoratori "
            "vengono dal CNEL o da stime. Se le sezioni di un accordo ripetono "
            "lo stesso numero, il totale del gruppo non indica lavoratori "
            "distinti. Un aggregatore usa un servizio di tabelle invece di "
            "una parte firmataria o una fonte ufficiale. Le sue regole vanno "
            "ricondotte per prime alla fonte. Le note tratte dai dati sono in inglese."
        ),
        "",
        (
            "I gruppi sono ordinati per lavoratori coperti, poi per regole deboli "
            "(`assumed` o `missing`). Anche i CCNL di ogni gruppo seguono "
            "questo ordine. *Aggregatore* indica un servizio di tabelle come "
            "fonte principale, non una parte firmataria o un ente ufficiale. "
            "Le sue regole vanno ricondotte per prime alla fonte. Il numero dei "
            "lavoratori è quello pubblicato dal CNEL per il codice del CCNL o, "
            "se manca, una stima. I CCNL di uno stesso comparto, come le quattro "
            "sezioni di Istruzione e Ricerca, ripetono lo stesso numero. Il totale "
            "del gruppo serve solo per ordinare i gruppi."
        ),
        "",
        _GROUP_HEADER,
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for sector, members in ordered:
        anchors = sorted(a.slug for a in members if a.slug in FIRST_ROUND)
        lines.append(
            f"| {sector} | {len(members)} | "
            f"{_thousands(sum(a.workers for a in members))} | "
            f"{sum(a.weak for a in members)} | {sum(a.derived for a in members)} | "
            f"{sum(a.verified for a in members)} | "
            f"{sum(a.aggregator for a in members)} | "
            f"{', '.join(f'`{a}`' for a in anchors) or 'nessuno'} |"
        )
    for sector, members in ordered:
        lines += [
            "",
            f"## {sector}",
            "",
            _CCNL_HEADER,
            "|---|---:|---|---:|---:|---:|---|---|---|",
        ]
        for item in sorted(members, key=_order):
            name = f"[`{item.slug}`](../contracts/{item.slug}.md)"
            if item.slug in FIRST_ROUND:
                name += " (riferimento)"
            source = (
                "aggregatore"
                if item.aggregator
                else "parte firmataria o fonte ufficiale"
            )
            lines.append(
                f"| {name} | {_thousands(item.workers)} | {item.readiness} | "
                f"{item.weak} | {item.derived} | {item.verified} | {source} | "
                f"{item.owner or 'nessuno'} | {item.review_due or 'nessuno'} |"
            )
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """Write the page, or check it with ``--check``.

    Returns:
        The exit code.
    """
    page = build_page(agreements())
    if "--check" in argv:
        if PAGE.read_text(encoding="utf-8") != page:
            print("docs/trust/review-plan.md is out of date.", file=sys.stderr)
            return 1
        print("OK: docs/trust/review-plan.md is up to date.")
        return 0
    PAGE.write_text(page, encoding="utf-8")
    print(f"Written {PAGE}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
