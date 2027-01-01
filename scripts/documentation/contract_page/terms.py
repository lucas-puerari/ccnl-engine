"""Extra monthly payments, ferie and expiry of a contract.

Like the pay tables, the text never depends on the date of the day: a tier of
ferie is dropped only when it ended before the last check of the data.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any, Final

from scripts.documentation.contract_page.italian import day

#: Names of the extra payments by number of monthly payments a year.
_EXTRA: Final = {
    "12": ": la tredicesima degli operai edili passa dalla Cassa edile",
    "13": ": 12 mesi più la tredicesima",
    "14": ": 12 mesi più la tredicesima e la quattordicesima",
}


def _number(value: object) -> str:
    """Return a count with the Italian comma and at most two decimals.

    Returns:
        ``22``, ``22,5`` or ``21,43``.
    """
    text = f"{Decimal(str(value)):.2f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def monthly_lines(parameters: dict[str, Any]) -> list[str]:
    """Return how many monthly payments a year has.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    months = str(parameters["additional_months"]["periods"][-1]["value"])
    lines = [
        "## Mensilità",
        "",
        (
            "Le mensilità sono le paghe mensili di un anno. Qui sono"
            f" {_number(months)} all'anno{_EXTRA.get(months, '')}."
        ),
        "",
    ]
    by_category = parameters.get("additional_months_by_category") or {}
    for category, value in by_category.items():
        own = str(value["periods"][-1]["value"])
        if own != months:
            lines.extend([f"Per la categoria {category}: {_number(own)}.", ""])
    return lines


def _seniority(months: int) -> str:
    if not months:
        return "All'inizio"
    years, rest = divmod(months, 12)
    if rest:
        return f"Dopo {months} mesi"
    return "Dopo 1 anno" if years == 1 else f"Dopo {years} anni"


def _span(tier: dict[str, Any]) -> str:
    """Return the dates that bound a tier, in brackets.

    Returns:
        The note, empty for a tier with no dates.
    """
    parts = []
    if tier.get("valid_from"):
        parts.append(f"dal {day(tier['valid_from'])}")
    if until := tier.get("valid_until"):
        last = date.fromisoformat(until) - timedelta(days=1)
        parts.append(f"fino al {day(last.isoformat())}")
    return f" ({' '.join(parts)})" if parts else ""


def _steps(rules: dict[str, Any], checked: str) -> list[tuple[str, str, str]]:
    """Return the days of ferie by seniority, for a worker with no role.

    The default of the rules counts only before the first tier: it stands for
    an unknown seniority, not for a new hire.

    Returns:
        Seniority, days and dates of each step, from the start of the employment.
    """
    tiers = sorted(
        (
            tier
            for tier in rules.get("entitlement_tiers") or ()
            if not tier.get("role")
            and not (tier.get("valid_until") and tier["valid_until"] <= checked)
        ),
        key=lambda tier: tier.get("service_months_min", 0),
    )
    steps = [
        (
            _seniority(tier.get("service_months_min", 0)),
            _number(tier["annual_days"]),
            _span(tier),
        )
        for tier in tiers
    ]
    if not tiers or tiers[0].get("service_months_min", 0):
        base = _number(rules.get("default_annual_days", rules.get("annual_days")))
        steps.insert(0, (_seniority(0), base, ""))
    return steps


def _phrase(rules: dict[str, Any], checked: str) -> str:
    steps = _steps(rules, checked)
    if len({(days, span) for _, days, span in steps}) == 1:
        return f"{steps[0][1]} giorni{steps[0][2]}"
    return ", ".join(
        f"{when.lower()} {days} giorni{span}" for when, days, span in steps
    )


def _changes(rules: dict[str, Any], checked: str) -> list[tuple[str, str]]:
    """Return the days that hold after each tier ending after the last check.

    Returns:
        Pairs of the date of the change and the days from it.
    """
    ends = {t.get("valid_until") for t in rules.get("entitlement_tiers") or ()}
    return [
        (day(end), _phrase(rules, end))
        for end in sorted(end for end in ends if end and end > checked)
    ]


def _moved_to_permits(rules: dict[str, Any]) -> dict[str, str]:
    """Return the hours of permit by seniority, by the day they start.

    A contract may turn the extra ferie of the longest-serving workers into
    hours of permit: without them a change reads as a plain loss.

    Returns:
        A sentence for each Italian date.
    """
    starts: dict[str, list[str]] = {}
    for permit in rules.get("permits") or ():
        for step in permit.get("seniority_hours") or ():
            if step.get("valid_from"):
                when = _seniority(step["service_months_min"]).lower()
                starts.setdefault(day(step["valid_from"]), []).append(
                    f"{_number(step['hours'])} ore {when}"
                )
    return {
        when: f" I giorni in più per anzianità diventano permessi: {', '.join(hours)}."
        for when, hours in starts.items()
    }


def _weeks(rules: dict[str, Any], checked: str) -> list[str]:
    """Return the days of each working week or rota written apart.

    Returns:
        One list item each.
    """
    lines = []
    for week in rules.get("week_days_annual_days") or ():
        later = "".join(
            f" Dal {when}: {days}." for when, days in _changes(week, checked)
        )
        lines.append(
            f"- Con la settimana di {week['days']} giorni:"
            f" {_phrase(week, checked)}.{later}"
        )
    for rota in rules.get("rota_annual_days") or ():
        name = rota["rota"].replace("_", " ").replace("+", " + ")
        lines.append(f"- Con il turno {name}: {_number(rota['annual_days'])} giorni.")
    return lines


def _entitlement(rules: dict[str, Any], checked: str) -> tuple[object, ...]:
    """Return what makes the days of two sets of rules differ.

    Returns:
        The days by seniority, and those of each working week.
    """
    return (_steps(rules, checked), _weeks(rules, checked))


def _groups(work_rules: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Return the leave rules written for a category, a level or a sector.

    Returns:
        Pairs of the Italian name of the group and its rules.
    """
    found = []
    scopes = [("", work_rules)] + [
        (f"settore {name.replace('_', ' ')}", rules)
        for name, rules in (work_rules.get("subsector_rules") or {}).items()
    ]
    for scope, rules in scopes:
        if scope and rules.get("leave_rules"):
            found.append((scope, rules["leave_rules"]))
        for key, word in (
            ("leave_rules_by_category", "categoria"),
            ("leave_rules_by_level", "livello"),
        ):
            for name, own in (rules.get(key) or {}).items():
                label = f"{word} {name.replace('_', ' ')}"
                found.append((f"{scope}, {label}" if scope else label, own))
    return found


def _general(rules: dict[str, Any], checked: str) -> list[str]:
    """Return the ferie of the contract as a whole.

    Rules that change after the last check read as one block for each period.

    Returns:
        The days, then on how long a week they are counted.
    """
    ends = _block_ends(rules, checked)
    lines = _period_blocks(rules, checked, ends) if ends else _days(rules, checked)
    if not rules.get("week_days_annual_days") and rules.get("ferie_week_days"):
        lines.extend([
            (
                "I giorni sono contati su una settimana di"
                f" {rules['ferie_week_days']} giorni lavorativi."
            ),
            "",
        ])
    return lines


def _block_ends(rules: dict[str, Any], checked: str) -> list[str]:
    """Return the dates after the last check on which the days change.

    Tiers of a role are not on the page, so their dates do not count.

    Returns:
        ISO dates, the first day of each new period.
    """
    sets = [rules, *(rules.get("week_days_annual_days") or ())]
    return sorted({
        tier["valid_until"]
        for own in sets
        for tier in own.get("entitlement_tiers") or ()
        if not tier.get("role") and (tier.get("valid_until") or "") > checked
    })


def _in_force(rules: dict[str, Any], on: str) -> dict[str, Any]:
    """Return rules with only the tiers in force on a date, without dates.

    Returns:
        A copy of the rules, their working weeks included.
    """
    tiers = [
        {k: v for k, v in tier.items() if k not in {"valid_from", "valid_until"}}
        for tier in rules.get("entitlement_tiers") or ()
        if (tier.get("valid_from") or on) <= on
        and (tier.get("valid_until") is None or on < tier["valid_until"])
    ]
    weeks = [_in_force(week, on) for week in rules.get("week_days_annual_days") or ()]
    return {**rules, "entitlement_tiers": tiers, "week_days_annual_days": weeks}


def _period_blocks(rules: dict[str, Any], checked: str, ends: list[str]) -> list[str]:
    """Return the days of each period under its dates.

    Returns:
        A bold line with the dates, then the days of the period, for each one.
    """
    moved = _moved_to_permits(rules)
    lines: list[str] = []
    for start, end in zip([None, *ends], [*ends, None], strict=True):
        parts = [f"dal {day(start)}"] if start else []
        if end:
            last = date.fromisoformat(end) - timedelta(days=1)
            parts.append(f"fino al {day(last.isoformat())}")
        title = " ".join(parts)
        lines.extend([f"**{title[0].upper()}{title[1:]}**", ""])
        lines.extend(_days(_in_force(rules, start or checked), checked, merge=True))
        if start and (note := moved.get(day(start))):
            lines.extend([note.strip(), ""])
    return lines


def _days(rules: dict[str, Any], checked: str, *, merge: bool = False) -> list[str]:
    """Return the days by seniority and by working week.

    Args:
        rules: The leave rules.
        checked: ISO date of the last check of the data.
        merge: Whether steps with the same days read as one sentence.

    Returns:
        A sentence, or a table by seniority, then the working weeks.
    """
    steps = _steps(rules, checked)
    alike = merge and len({(days, span) for _, days, span in steps}) == 1
    if len(steps) == 1 or alike:
        _, days, span = steps[0]
        lines = [f"{days} giorni di ferie all'anno, a tempo pieno{span}.", ""]
    else:
        lines = [
            "Giorni di ferie all'anno, a tempo pieno, secondo l'anzianità.",
            "",
            "| Anzianità | Giorni all'anno |",
            "|---|---:|",
            *(f"| {when} | {days}{span} |" for when, days, span in steps),
            "",
        ]
    if weeks := _weeks(rules, checked):
        lines.extend([*weeks, ""])
    return lines


def leave_lines(work_rules: dict[str, Any], checked: str) -> list[str]:
    """Return the days of ferie of a year.

    Args:
        work_rules: The work rules of the contract file.
        checked: ISO date of the last check of the data.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    rules = work_rules.get("leave_rules")
    lines = ["## Ferie", ""]
    lines.extend(_general(rules, checked) if rules else [])
    general = _entitlement(rules, checked) if rules else None
    others = [
        line
        for name, own in _groups(work_rules)
        if _entitlement(own, checked) != general
        for line in (
            f"- {name[0].upper()}{name[1:]}: {_phrase(own, checked)}.",
            *(f"    {week}" for week in _weeks(own, checked)),
        )
    ]
    if others:
        intro = (
            "Alcuni gruppi hanno regole diverse:"
            if rules
            else "Giorni di ferie all'anno, solo per questi gruppi:"
        )
        lines.extend([intro, "", *others, ""])
    if not rules and not others:
        return [*lines, "I giorni di ferie non sono nei dati di questa pagina.", ""]
    counted = rules and (
        rules.get("ferie_week_days") or rules.get("week_days_annual_days")
    )
    example = "" if counted else ", per esempio con un'altra settimana di lavoro,"
    closing = f"In casi particolari{example} i giorni possono essere diversi."
    return [*lines, closing, ""]


def expiry_lines(meta: dict[str, Any], checked: str | None) -> list[str]:
    """Return the expiry written in the contract.

    Args:
        meta: The metadata of the contract file.
        checked: ISO date of the last check of the data, ``None`` without one.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    expiry = (meta.get("validity") or {}).get("valid_until")
    text = (
        f"Il contratto indica come scadenza il {day(expiry)}."
        if expiry
        else "La data di scadenza non è nei dati di questa pagina."
    )
    if expiry and checked and expiry < checked:
        text += (
            " All'ultimo controllo dei dati questa data era già passata: verifica"
            " se il contratto è stato rinnovato."
        )
    return ["## Scadenza del contratto", "", text, ""]
