"""The apprenticeship tracks of a contract, in words a reader knows."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from scripts.documentation.contract_page.italian import collapsed
from scripts.documentation.contract_page.tracks import track_names


def _apprentice_pay(period: dict[str, Any]) -> str:
    """Return the pay of a phase in words.

    Returns:
        A share of the pay of the final level, or the level it is taken from.
    """
    if period.get("midpoint_to_destination"):
        return "a metà tra il livello di partenza e quello finale"
    if period.get("percentage") is not None:
        share = (Decimal(str(period["percentage"])) * 100).normalize()
        return f"{share:f}".replace(".", ",") + "% del livello finale"
    below = period.get("levels_below")
    if below is None:
        return "non indicata"
    if not below:
        return "come il livello finale"
    return "un livello sotto" if below == 1 else f"{below} livelli sotto"


def _phase(period: dict[str, Any]) -> str:
    end = period.get("months_until")
    return (
        f"| {period.get('months_from', '-')}"
        f" | {'fine' if end is None else end} | {_apprentice_pay(period)} |"
    )


def apprentice_lines(tracks: list[dict[str, Any]]) -> list[str]:
    """Return the phases of each apprenticeship track, closed.

    Returns:
        Markdown lines; none when the data hold no track.
    """
    if not tracks:
        return []
    lines = [
        (
            "La paga dell'apprendista cresce a fasi: una percentuale della paga"
            " del livello finale, oppure la paga di uno o più livelli sotto."
        ),
        "",
    ]
    for track, name in zip(tracks, track_names(tracks), strict=True):
        levels = track.get("destination_levels", [])
        final = "Per il livello" if len(levels) == 1 else "Per i livelli"
        periods = track.get("periods", [])
        phases = (
            [
                "| Dal mese | Al mese | Paga |",
                "|---:|---:|---|",
                *(_phase(period) for period in periods),
            ]
            if periods
            else ["Le fasi non sono nei dati."]
        )
        title = f"{final} {', '.join(levels) or '-'}"
        if name:
            title += f": {name}"
        lines.extend(collapsed(title, phases))
    return collapsed("Apprendistato: la paga di chi impara il lavoro", lines)
