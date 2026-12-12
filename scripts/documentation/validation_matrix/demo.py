"""The independent comparisons of each CCNL, as the demo shows them.

For the CCNL a user picks, the demo tells which totals an independent
output verified, in which documented scenario, and which totals no
external comparison covers yet (the employer cost included).  This module
renders that view from the validation packets and the validation matrix
into ``demo/validation.json``; :func:`main` of the matrix writes and checks
it with the page and its summary of the independent comparisons.

Each scenario lists its totals in three groups: ``matched`` within the
tolerance, ``explained`` (a difference the packet explains item by item)
and ``not_compared``.  ``uncovered`` lists the totals no independent output
covers in any scenario.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any, Final

from scripts.provenance.reference_case.check import AXES
from scripts.provenance.validation_packet.check import (
    INDEPENDENCE_OF,
    PACKETS_DIR,
    RESULTS,
    packet_errors,
)

if TYPE_CHECKING:
    from scripts.documentation.validation_matrix.generate import Row

__all__ = ["comparisons", "render"]

_PROVIDER: Final = "provider output"


def _scenario(packet: dict[str, Any]) -> dict[str, Any]:
    inputs = packet["inputs"]
    groups: dict[str, list[str]] = {"matched": [], "explained": [], "not_compared": []}
    for output in packet["outputs"]:
        if output["result"] == "match":
            group = "matched"
        elif RESULTS[output["result"]]:
            group = "explained"
        else:
            group = "not_compared"
        groups[group].append(output["output"])
    return {
        "scenario": inputs["scenario"],
        "level": inputs["level_code"],
        "period": f"{inputs['year']}-{inputs['month']:02d}",
        "provider": packet["versions"]["provider"],
        **groups,
    }


def comparisons(rows: dict[str, Row]) -> dict[str, Any]:
    """Return the independent comparisons of each CCNL of ``rows``.

    Returns:
        ``{"totals": [...], "ccnl": {id: {"scenarios", "covered",
        "uncovered"}}}``; a CCNL no independent output covers is left out,
        so the demo reads it as uncovered on every total.
    """
    scenarios: dict[str, list[dict[str, Any]]] = {}
    for path in sorted(PACKETS_DIR.glob("*.json")):
        packet: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        kind = packet["artifact"]["kind"]
        if packet_errors(packet) or INDEPENDENCE_OF[kind] != _PROVIDER:
            continue
        scenarios.setdefault(packet["inputs"]["ccnl_id"], []).append(_scenario(packet))
    found: dict[str, Any] = {}
    for ccnl, row in rows.items():
        covered = [a for a in AXES if row.covered(a, _PROVIDER)]
        if covered or ccnl in scenarios:
            found[ccnl] = {
                "scenarios": scenarios.get(ccnl, []),
                "covered": covered,
                "uncovered": [a for a in AXES if a not in covered],
            }
    return {"totals": list(AXES), "ccnl": found}


def render(rows: dict[str, Row]) -> str:
    """Return the text of ``demo/validation.json``.

    Returns:
        Indented JSON with a trailing newline.
    """
    return json.dumps(comparisons(rows), indent=2, ensure_ascii=False) + "\n"
