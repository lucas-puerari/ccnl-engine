"""Link contract readers to the underlying repository evidence."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

_REPOSITORY = "https://github.com/lucas-puerari/italian-payroll-engine/blob/main"
_KNOWLEDGE = "src/italian_payroll_engine/knowledge"


def _document(root: Path, path: str, label: str) -> str:
    """Link an evidence file when present, otherwise name the missing item."""
    return (
        f"[{label}]({_REPOSITORY}/{path})"
        if (root / path).is_file()
        else f"{label}: assente"
    )


def tail_section(ccnl_id: str, root: Path) -> list[str]:
    """Build the evidence links, data link and optional usage example."""
    census = _document(root, f"{_KNOWLEDGE}/census/{ccnl_id}.json", "Censimento")
    survey = _document(
        root, f"scripts/completeness/surveys/{ccnl_id}.json", "Esame del testo"
    )
    data_url = f"{_REPOSITORY}/{_KNOWLEDGE}/agreement/{ccnl_id}.json"
    lines = [
        "## Prove { #prove }",
        "",
        f"- {census}: requisiti, regole, limiti e casi di prova.",
        f"- {survey}: testo esaminato, clausole ed esclusioni.",
        "",
        "## Dati",
        "",
        f"Il file da cui nasce questa pagina: [`agreement/{ccnl_id}.json`]({data_url}).",
        "",
    ]
    example_path = f"docs/examples/agreement/{ccnl_id}/example.py"
    if (root / example_path).exists():
        lines.extend([
            "## Esempio in Python",
            "",
            "```python",
            f'--8<-- "{example_path}"',
            "```",
            "",
        ])
    return lines
