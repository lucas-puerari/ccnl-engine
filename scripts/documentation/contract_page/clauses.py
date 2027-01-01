"""The clauses of a contract by topic, from its census.

A worker reads which clauses were found, in which article and what the
engine does with each.  The notes for the maintainers of the data
(``remediation``, ``rule``, ``scenarios``) stay in the census file.
"""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, Final

from italian_payroll_engine.agreement.census.loaders import load_census
from italian_payroll_engine.agreement.census.models import CensusOrigin, RuleState
from scripts.documentation.contract_page.italian import article, collapsed
from scripts.documentation.contract_page.labels import institute_labels, require_labels

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.census.models import Requirement

#: Topics in the order of the page.
TOPICS: Final = (
    "Paga base",
    "Scatti e premi di anzianità",
    "Inquadramento e apprendistato",
    "Tredicesima, quattordicesima e premi",
    "Orario, straordinari e turni",
    "Domeniche e festività",
    "Ferie, permessi e congedi",
    "Malattia e infortunio",
    "Maternità, paternità e famiglia",
    "Indennità, trasferte e rimborsi",
    "Part-time e contratti a termine",
    "Fondi, previdenza e welfare",
    "Trattenute, sindacato e sanzioni",
    "Fine del rapporto e TFR",
    "Contributi e imposte",
    "Altro",
)

STATES: Final[dict[RuleState, str]] = {
    RuleState.IMPLEMENTED: "calcolata",
    RuleState.ZERO: "calcolata: il contratto non prevede importi",
    RuleState.NOT_APPLICABLE: "non cambia la busta paga",
    RuleState.UNVERIFIED: "calcolata, lettura da confermare",
    RuleState.ABSENT: "non ancora calcolata",
}

#: What each state of :data:`STATES` says to a reader.
_MEANINGS: Final = (
    ("calcolata", "il motore applica la regola."),
    (
        "calcolata: il contratto non prevede importi",
        "la regola dice che non spetta nulla in più.",
    ),
    (
        "non cambia la busta paga",
        "il contratto non la applica a quel caso, o non porta un importo da calcolare.",
    ),
    (
        "calcolata, lettura da confermare",
        "il motore la calcola, ma la nostra lettura del testo non è confermata.",
    ),
    ("non ancora calcolata", "la regola vale, ma il motore non la calcola."),
    ("lettura da completare", "il testo di quella clausola è ancora da leggere."),
)

#: The clauses the engine computes, with a confirmed reading or not.
_COMPUTED: Final = frozenset({
    RuleState.IMPLEMENTED,
    RuleState.ZERO,
    RuleState.UNVERIFIED,
})


def _article(row: Requirement, documents: dict[str, str]) -> str:
    """Return the article of a clause, linked to its document when public.

    Returns:
        The section of the source; a dash when the text was not read yet.
    """
    if row.source is None:
        return "-"
    section = article(row.source.section)
    url = documents.get(row.source.document_id, "")
    if not url.startswith(("http://", "https://")):
        return section
    return f"{section} [↗]({url})"


def _times(count: int) -> str:
    return f" ({count} clausole)" if count > 1 else ""


def _summary(topic: str, rows: list[Requirement]) -> str:
    computed = sum(row.state in _COMPUTED for row in rows)
    clauses = "1 clausola" if len(rows) == 1 else f"{len(rows)} clausole"
    done = "1 calcolata" if computed == 1 else f"{computed} calcolate"
    return f"{topic}: {clauses}, {done}"


def _topic_block(
    topic: str, rows: list[Requirement], documents: dict[str, str]
) -> list[str]:
    labels = institute_labels()
    lines = Counter(
        (
            labels[row.institute]["label"],
            _article(row, documents),
            "lettura da completare"
            if row.origin is CensusOrigin.SEEDED
            else STATES[row.state],
        )
        for row in rows
    )
    table = [
        f"| {label}{_times(count)} | {article} | {state} |"
        for (label, article, state), count in sorted(lines.items())
    ]
    return [
        f'??? note "{_summary(topic, rows)}"',
        "    | Argomento | Articolo | Nel calcolo |",
        "    |---|---|---|",
        *(f"    {line}" for line in table),
        "",
    ]


def clause_lines(ccnl_id: str, documents: dict[str, str]) -> list[str]:
    """Return the section with every clause of the contract by topic.

    Args:
        ccnl_id: The contract.
        documents: Address of each cited document, by its id.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    census = load_census(ccnl_id)
    lines = ["## Cosa prevede il contratto", ""]
    if census is None or not census.requirements:
        return [
            *lines,
            *collapsed(
                "Clausole del testo: non ancora lette",
                ["Il testo non è ancora stato letto clausola per clausola."],
                "info",
            ),
        ]
    rows = census.requirements
    require_labels({row.institute for row in rows})
    by_topic: dict[str, list[Requirement]] = {topic: [] for topic in TOPICS}
    for row in rows:
        by_topic[institute_labels()[row.institute]["topic"]].append(row)
    lines.extend(
        collapsed(
            "Come leggere le clausole",
            [
                (
                    "Una clausola è una regola del contratto. Qui ci sono quelle"
                    " che toccano la paga, raggruppate per argomento, con"
                    " l'articolo da cui vengono. Una clausola calcolata entra nel"
                    " conto quando serve: la malattia, per esempio, conta se la"
                    " indichi."
                ),
                "",
                "Nella colonna «Nel calcolo»:",
                "",
                *(f"- **{state}:** {meaning}" for state, meaning in _MEANINGS),
                "",
                (
                    "Una clausola ha una risposta quando è calcolata con una"
                    " lettura confermata, o quando non cambia la busta paga."
                    " Quelle che non cambiano la busta paga non sono contate tra"
                    " le «calcolate»."
                ),
            ],
            "info",
        )
    )
    for topic, clauses in by_topic.items():
        if clauses:
            lines.extend(_topic_block(topic, clauses, documents))
    return lines
