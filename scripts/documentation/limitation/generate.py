"""Render the model limitations of a CCNL for its documentation page.

The "Semplificazioni note" section of a contract page is generated from the
limitation registry: the limitations the simplification notes of the CCNL
declare, then the engine limitations whose rulesets include it.  The
simplification notes without a monetary impact follow, as plain notes.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.facade import NoteKind
from italian_payroll_engine.limitation.loaders import load_engine_limitations

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.limitation.models import ModelLimitation
    from italian_payroll_engine.limitation.scope.models import LimitationScope

_INTRO = (
    "Ogni voce è un limite noto del modello. Un limite aperto che può cambiare"
    " gli importi (`yes` o `unknown`) blocca il pagamento di ogni risultato a cui"
    " si applica (`open_limitation`); il risultato elenca quelli che lo riguardano"
    " in `assurance.limitations`."
)


def ccnl_registry(ccnl: CCNL) -> tuple[ModelLimitation, ...]:
    """Return the limitations of the registry that concern *ccnl*.

    Returns:
        The limitations of its notes, then the engine limitations whose
        rulesets include it.
    """
    engine = tuple(
        lim for lim in load_engine_limitations() if ccnl.meta.ccnl_id in lim.rulesets
    )
    return (*ccnl.limitations, *engine)


def _scope_text(capability: str, scope: LimitationScope) -> str:
    if scope.trigger == "outside_input":
        return "un fatto che la richiesta non può esprimere: non compare in un calcolo"
    parts = [f"si applica `{capability}`"]
    if scope.trigger == "path":
        parts.append("il calcolo passa da quella parte del motore")
    for label, values in (
        ("tipo di rapporto", scope.contract_types),
        ("livello", scope.levels),
        ("categoria", scope.worker_categories),
        ("tipo di calcolo", scope.run_kinds),
    ):
        if values is not None:
            parts.append(f"{label}: {', '.join(sorted(values))}")
    if scope.seniority_months_from is not None:
        parts.append(f"almeno {scope.seniority_months_from} mesi di anzianità")
    if scope.headcount_from is not None:
        parts.append(f"almeno {scope.headcount_from} dipendenti")
    if scope.effective_from is not None:
        parts.append(f"dal {scope.effective_from.isoformat()}")
    if scope.effective_until is not None:
        parts.append(f"prima del {scope.effective_until.isoformat()}")
    return "; ".join(parts)


def _limitation_block(lim: ModelLimitation) -> list[str]:
    kind = "warning" if lim.blocks else "note"
    impact = f"effetto sugli importi: {lim.monetary_impact}"
    title = f"{lim.id} · {lim.capability} · {impact} · {lim.status}"
    return [
        f'!!! {kind} "{title}"',
        *(f"    {line.rstrip()}" for line in lim.summary.splitlines()),
        "",
        f"    **Quando:** {_scope_text(lim.capability, lim.applies_when)}.",
        "",
        f"    **Come si risolve:** {lim.remediation}",
        "",
    ]


def limitation_lines(ccnl: CCNL) -> list[str]:
    """Render the section on known simplifications of the page of *ccnl*.

    Returns:
        Markdown lines, empty when the CCNL has no simplification.
    """
    registry = ccnl.limitations
    plain = [
        note.text
        for note in ccnl.coverage.notes
        if note.kind is NoteKind.SIMPLIFICATION and note.limitation is None
    ]
    lines = [
        "## Semplificazioni note",
        "",
        "### Di questo contratto",
        "",
        _INTRO,
        "",
    ]
    if not registry and not plain:
        lines.extend(["Nessuna semplificazione registrata.", ""])
    for lim in registry:
        lines.extend(_limitation_block(lim))
    if plain:
        lines.extend(["### Senza effetto sugli importi", ""])
        for text in plain:
            lines.append('!!! note ""')
            lines.extend(f"    {line.rstrip()}" for line in text.splitlines())
            lines.append("")
    lines.extend([
        "### Di tutto il motore",
        "",
        (
            "I limiti e i blocchi che si applicano sono nel"
            " [risultato](../../trust/reading-a-result.md#model-limitations)."
        ),
        "",
    ])
    return lines
