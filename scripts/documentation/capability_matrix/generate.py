"""Generate docs/contracts/capability-matrix.md from knowledge-base JSON files.

The page has two tables, both derived from the capability registry:

- per capability: implementation, applicability, handler, facts and
  variants from the registry, and the provenance of the payable rules it
  reads;
- per CCNL: the coverage of the core payroll path and the capabilities its
  data leave partial, the same cells as the contracts index
  (:func:`scripts.documentation.coverage.coverage_cells`).

Run with::

    uv run python scripts/documentation/capability_matrix/generate.py

Check for drift without writing (for CI)::

    uv run python scripts/documentation/capability_matrix/generate.py --check
"""

from __future__ import annotations

import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from ccnl_engine.capability.loaders import (
    load_capability_catalog,
)
from ccnl_engine.capability.registry.models import CapabilityImplementation
from scripts.documentation.coverage.loaders import (
    bundled_ccnls,
    capability_scope,
    latest_catalog_year,
    registry_summary,
)
from scripts.provenance.rules import count_by_capability, inventory

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ccnl_engine.capability.registry.models import (
        CapabilityCatalog,
        CapabilityEntry,
    )

__all__ = [
    "build_page",
    "capability_label",
    "capability_rows",
    "latest_catalog_year",
    "main",
]

_WEAK_SOURCES = ("assumed", "missing")

_AUTO_COMMENT = (
    "<!-- auto-generated; run: uv run python "
    "scripts/documentation/capability_matrix/generate.py -->\n"
)
_DATE_LINE_RE = re.compile(r"<!-- generated: \d{4}-\d{2}-\d{2} -->\n?")

_PREAMBLE = """\
# Matrice delle funzioni {{ #capability-matrix }}

Cosa calcola il motore per l'anno fiscale {year} e quali fonti sostengono i dati
inclusi. Questa pagina deriva dal registro delle funzioni
(`knowledge/capability/registry/{year}.json`), dalle fonti delle regole che
incidono sul pagamento, dalle note `missing` e dai limiti del modello dei
{count} CCNL inclusi. Il rapporto delle funzioni di ogni calcolo, l'[indice
dei CCNL](index.md) e questa pagina usano lo stesso registro.

→ [Stati delle fonti](../trust/what-is-verified.md) ·
[Affidabilità del risultato](../trust/index.md)

## Funzioni {{ #capabilities }}

Per controllare una funzione, cerca la sua riga. Per un contratto, apri la
pagina dalla [copertura dei CCNL](register/index.md#tabella). La presenza
di una funzione non rende pagabile ogni risultato: controlla `result.blockers`.
Le descrizioni e le note tratte dai dati sono in inglese.

Ogni funzione ha un **ambito**: `core` (calcolata o decisa a ogni esecuzione,
il percorso valutato nell'indice dei contratti), `scenario` (un evento, una
cessazione o una funzione decisa che il motore copre solo in parte) oppure
`outside_input`. Ogni funzione dichiara anche:

- **Attuazione:** `native` (regole incluse e dati della richiesta),
  `caller_supplied` (un'aliquota o un importo dato da chi chiama sostituisce
  una regola), `partial` (solo le varianti elencate) oppure `unsupported`.
- **Quando si applica:** `always`; `decided` dal responsabile della decisione;
  `event` (la richiesta indica un evento della funzione); `termination_run`
  (il calcolo chiude il rapporto); `outside_input` (la richiesta non ha un
  campo per il dato necessario: un caso con quel dato è fuori dagli input
  del motore).
- **Gestore:** il codice che decide e traccia la funzione (`pipeline`, `event`,
  `decision`). Una funzione non supportata non ha un gestore.
- **Dati:** quelli letti dalla richiesta. Per `outside_input`, il dato che
  manca nella richiesta.

Ogni calcolo indica per ogni funzione `applicable`, `not_applicable` oppure
`outside_input`. Solo una funzione applicabile può lasciare un vuoto. Una
funzione non supportata blocca il pagamento. Una funzione parziale eseguita
rende parziale la copertura e blocca il pagamento.

| Etichetta | Significato |
|---|---|
| verificato | Una persona identificata ha controllato tutte le regole incluse lette |
| fornito dal chiamante | Aliquote o importi forniti sostituiscono una regola |
| attuato | Calcolata; le regole incluse che legge, se presenti, citano una fonte |
| semplificato | Parziale oppure legge una regola `assumed` o `missing` |
| non disponibile | Non calcolata dal motore |

La colonna delle regole conta le regole incluse che incidono sul pagamento e
che ogni funzione legge, per stato della fonte: verified / derived / assumed /
missing. "nessuna regola inclusa" indica che la funzione non legge tabelle
incluse: calcola con le formule del motore o gli importi dichiarati.
"""


def capability_label(entry: CapabilityEntry, counts: Mapping[str, int]) -> str:
    """Return the matrix label of one registry capability.

    Args:
        entry: The registry entry.
        counts: Payable rules the capability reads, by provenance status.

    Returns:
        ``unavailable``, ``caller-supplied``, ``simplified``, ``verified`` or
        ``implemented``, the first that applies.
    """
    implementation = entry.implementation
    if implementation is CapabilityImplementation.UNSUPPORTED:
        return "non disponibile"
    if implementation is CapabilityImplementation.CALLER_SUPPLIED:
        return "fornito dal chiamante"
    if implementation is CapabilityImplementation.PARTIAL or any(
        counts.get(status, 0) for status in _WEAK_SOURCES
    ):
        return "semplificato"
    total = sum(counts.values())
    if total and counts.get("verified", 0) == total:
        return "verificato"
    return "attuato"


def _rules(counts: Mapping[str, int]) -> str:
    if not counts:
        return "nessuna regola inclusa"
    return " / ".join(
        str(counts.get(s, 0)) for s in ("verified", "derived", "assumed", "missing")
    )


def capability_rows(
    catalog: CapabilityCatalog, by_capability: Mapping[str, Mapping[str, int]]
) -> list[str]:
    """Return the capability table, header included.

    Args:
        catalog: Capability registry of the year.
        by_capability: Payable rules per capability and provenance status.

    Returns:
        Markdown table lines, one row per registry capability.
    """
    lines = [
        (
            "| Funzione | Descrizione | Ambito | Livello | Attuazione"
            " | Quando si applica | Gestore | Dati | Varianti | Etichetta"
            " | Regole (v / d / a / m) |"
        ),
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for entry in catalog.capabilities:
        counts = by_capability.get(entry.feature, {})
        facts = ", ".join(f"`{f}`" for f in entry.required_facts) or "nessuno"
        variants = ", ".join(entry.variants) or "nessuna"
        lines.append(
            f"| `{entry.feature}` | {entry.description} | {capability_scope(entry)} "
            f"| {entry.layer.value} | {entry.implementation.value} "
            f"| {entry.applies_when.value} "
            f"| {entry.handler.value if entry.handler else 'nessuno'} | {facts} "
            f"| {variants} | {capability_label(entry, counts)} | {_rules(counts)} |"
        )
    return lines


def build_page(year: int) -> str:
    """Build the full capability-matrix markdown page.

    Args:
        year: Fiscal year of the capability registry.

    Returns:
        Markdown string for docs/contracts/capability-matrix.md.
    """
    catalog = load_capability_catalog(year)
    rules = inventory()
    lines: list[str] = [
        _AUTO_COMMENT,
        f"<!-- generated: {datetime.now(tz=UTC).date()} -->\n",
        _PREAMBLE.format(year=year, count=len(bundled_ccnls())),
        *[
            line.replace("| Scope |", "| Ambito |")
            for line in registry_summary(catalog)
        ],
        "",
        *capability_rows(catalog, count_by_capability(rules)),
        "",
        (
            "Per le righe di ogni contratto, vedi l'"
            "[indice dei contratti](register/index.md#tabella)."
        ),
    ]
    return "\n".join(lines) + "\n"


def _strip_date(text: str) -> str:
    return _DATE_LINE_RE.sub("", text)


def main() -> None:
    """Write the page, or check it for drift with ``--check``."""
    root = Path(__file__).resolve().parents[3]
    capability_matrix = root / "docs" / "contracts" / "capability-matrix.md"
    generated = build_page(latest_catalog_year())
    rows = generated.count("\n| ")
    if "--check" not in sys.argv:
        capability_matrix.write_text(generated, encoding="utf-8")
        print(f"Written {capability_matrix} ({rows} rows).")
        return
    committed = capability_matrix.read_text(encoding="utf-8")
    if _strip_date(generated) != _strip_date(committed):
        print("docs/contracts/capability-matrix.md is out of date.", file=sys.stderr)
        print(
            "Run: uv run python scripts/documentation/capability_matrix/generate.py",
            file=sys.stderr,
        )
        print("and commit the result.", file=sys.stderr)
        sys.exit(1)
    print(f"OK: docs/contracts/capability-matrix.md is up to date ({rows} rows).")


if __name__ == "__main__":
    main()
