"""Render the model limitations of a CCNL for its documentation page.

The contract page separates holding entries from closed entries in the
limitation registry. Notes without a monetary impact follow on their own.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.facade import NoteKind
from italian_payroll_engine.limitation.loaders import load_engine_limitations
from italian_payroll_engine.limitation.models import HOLDING
from italian_payroll_engine.limitation.scope.models import LimitationTrigger

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.limitation.models import ModelLimitation
    from italian_payroll_engine.limitation.scope.models import LimitationScope

CLOSURE_LABELS = {
    "source": "chiuso con una fonte",
    "decision": "chiuso con una nostra scelta",
}

_INTRO = (
    "Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento"
    " se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti"
    " che lo riguardano in `assurance.limitations`."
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
    parts = {
        LimitationTrigger.OUTSIDE_INPUT: ["voce informativa, non associata ai calcoli"],
        LimitationTrigger.OWED: ["ogni cedolino nel campo di applicazione"],
        LimitationTrigger.RUN: [f"si applica `{capability}`"],
        LimitationTrigger.PATH: ["il calcolo passa da quella parte del motore"],
    }[scope.trigger]
    for label, values in (
        ("tipo di rapporto", scope.contract_types),
        ("livello", scope.levels),
        ("categoria", scope.worker_categories),
        ("tipo di calcolo", scope.run_kinds),
        ("sezione", scope.subsectors),
        ("ruolo", scope.roles),
    ):
        if values is not None:
            parts.append(f"{label}: {', '.join(sorted(values))}")
    if scope.seniority_months_from is not None:
        parts.append(f"almeno {scope.seniority_months_from} mesi di anzianità")
    if scope.headcount_from is not None:
        parts.append(f"almeno {scope.headcount_from} dipendenti")
    if scope.hired_by is not None:
        parts.append(f"assunzione entro il {scope.hired_by.isoformat()}")
    if scope.effective_from is not None:
        parts.append(f"dal {scope.effective_from.isoformat()}")
    if scope.effective_until is not None:
        parts.append(f"prima del {scope.effective_until.isoformat()}")
    return "; ".join(parts)


def _limitation_block(lim: ModelLimitation) -> list[str]:
    holding = lim.status in HOLDING
    kind = (
        "warning"
        if lim.blocks
        and lim.applies_when.trigger is not LimitationTrigger.OUTSIDE_INPUT
        else "note"
    )
    scope_label = "Quando" if holding else "Ambito registrato"
    action_label = "Come si risolve" if holding else "Nota di chiusura"
    impact = f"effetto sugli importi: {lim.monetary_impact}"
    status = (
        CLOSURE_LABELS[lim.resolved_by] if lim.resolved_by is not None else lim.status
    )
    title = f"{lim.id} · {lim.capability} · {impact} · {status}"
    return [
        f'!!! {kind} "{title}"',
        *(f"    {line.rstrip()}" for line in lim.summary.splitlines()),
        "",
        f"    **{scope_label}:** {_scope_text(lim.capability, lim.applies_when)}.",
        "",
        f"    **{action_label}:** {lim.remediation}",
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
        "### Limiti ancora validi per questo contratto",
        "",
        _INTRO,
        "",
    ]
    holding = [lim for lim in registry if lim.status in HOLDING]
    closed = [lim for lim in registry if lim.status not in HOLDING]
    if not holding:
        lines.extend([
            "Nessun limite ancora valido registrato per questo contratto.",
            "",
        ])
    for lim in holding:
        lines.extend(_limitation_block(lim))
    if closed:
        lines.extend([
            "### Voci chiuse",
            "",
            "Solo per memoria, non sono più limiti.",
            "",
        ])
        for lim in closed:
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
