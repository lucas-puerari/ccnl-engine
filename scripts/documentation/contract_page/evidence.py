"""Link contract readers to the underlying repository evidence."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

_REPOSITORY = "https://github.com/lucas-puerari/italian-payroll-engine/blob/main"
_KNOWLEDGE = "src/italian_payroll_engine/knowledge"
_PERIOD = "tests/knowledge/italian_payroll_engine/period"


def _document(root: Path, path: str, label: str) -> str:
    """Look up an evidence file.

    Returns:
        The Markdown link, or a note that the file is absent.
    """
    return (
        f"[{label}]({_REPOSITORY}/{path})"
        if (root / path).is_file()
        else f"{label}: assente"
    )


def _case_links(root: Path, folder: str, ccnl_id: str) -> str:
    """Find the agreement's evidence files in one family.

    Returns:
        Markdown links, or a note that there are no files.
    """
    prefix = f"{ccnl_id}_"
    directory = f"{_PERIOD}/{folder}"
    return (
        ", ".join(
            f"[{path.stem.removeprefix(prefix)}]({_REPOSITORY}/{directory}/{path.name})"
            for path in sorted((root / directory).glob(f"{prefix}*.json"))
        )
        or "nessuno"
    )


def tail_section(ccnl_id: str, root: Path) -> list[str]:
    """Build the end of the technical register.

    Returns:
        Markdown lines for the evidence, data and optional example.
    """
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
        "### Confronti { #confronti }",
        "",
        (
            "- Pacchetti (scenari, importi, esiti e limiti): "
            f"{_case_links(root, 'validation_packet', ccnl_id)}."
        ),
        f"- Casi di riferimento: {_case_links(root, 'reference_case', ccnl_id)}.",
        (
            "- Altre prove: [buste paga osservate]"
            f"({_REPOSITORY.replace('/blob/', '/tree/')}/{_PERIOD}/observed_payslip), "
            f"[calcoli manuali]({_REPOSITORY}/{_PERIOD}/sector/scenarios.json)."
        ),
        "",
        "## Dati",
        "",
        (
            "Il file da cui nasce questa pagina: "
            f"[`agreement/{ccnl_id}.json`]({data_url})."
        ),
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
