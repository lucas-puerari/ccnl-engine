"""The pay of a contract by level: minimums, seniority raises, apprentices.

The tables name the date each amount starts from and never the date of the
day, so a committed page stays right until the data change.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Final
from urllib.parse import urlencode

from scripts.documentation.contract_page.italian import cell, collapsed, day, euro

if TYPE_CHECKING:
    from collections.abc import Iterable

_FORM: Final = "https://github.com/lucas-puerari/italian-payroll-engine/issues/new"
#: Fixed elements every worker of the level has, printed beside the minimum.
_COMMON: Final = re.compile(r"^(contingenza|edr|contingenza_edr)$", re.IGNORECASE)

type Periods = list[dict[str, Any]]


def _at(periods: Periods, start: str) -> str | None:
    """Return the amount in force on a date.

    Returns:
        The amount of the period that holds *start*, ``None`` outside all.
    """
    for period in periods:
        until = period.get("valid_until")
        if period["valid_from"] <= start and (until is None or start < until):
            value = period.get("value") or period.get("amount")
            return None if value is None else str(value)
    return None


def _ordered(levels: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(levels, key=lambda level: level.get("order", 0), reverse=True)


def _starts(tables: Iterable[Periods], checked: str) -> list[str]:
    """Return the starts of the minimums a worker needs.

    The one in force when the contract was last checked and every later one;
    the one before too when no rise follows, so that the last rise shows.

    Returns:
        ISO dates, the oldest first.
    """
    starts = sorted({period["valid_from"] for periods in tables for period in periods})
    past = [start for start in starts if start <= checked]
    later = starts[len(past) :]
    return [*past[-1 if later else -2 :], *later]


def _common_elements(level: dict[str, Any], start: str) -> Decimal:
    """Return contingenza and EDR of a level on a date.

    Returns:
        Their sum, zero when the level has none.
    """
    return sum(
        (
            Decimal(_at(item["monthly"]["periods"], start) or 0)
            for item in level.get("fixed_allowances") or ()
            if _COMMON.match(item["code"])
        ),
        Decimal(0),
    )


def _common_known(level: dict[str, Any], start: str) -> Decimal | None:
    """Return contingenza and EDR of a level on a date, when all are known.

    Returns:
        Their sum; ``None`` when the level has none or one has no amount.
    """
    amounts = [
        _at(item["monthly"]["periods"], start)
        for item in level.get("fixed_allowances") or ()
        if _COMMON.match(item["code"])
    ]
    known = [Decimal(amount) for amount in amounts if amount is not None]
    if not known or len(known) < len(amounts):
        return None
    return sum(known, Decimal(0))


def _totals(
    levels: list[dict[str, Any]], tables: dict[str, Periods], at: str, last: str
) -> dict[str, Decimal]:
    """Return the minimum plus contingenza and EDR of every level on a date.

    The table shows contingenza and EDR on its last date: a sum that used
    another amount would not match what the row shows.

    Args:
        levels: The levels of the table.
        tables: The minimums of each level.
        at: ISO date of the sum.
        last: ISO date of the column of contingenza and EDR.

    Returns:
        The sum by level code; empty when any level lacks a part of it.
    """
    totals: dict[str, Decimal] = {}
    for level in levels:
        minimum = _at(tables[level["code"]], at)
        common = _common_known(level, at)
        if minimum is None or common is None or common != _common_known(level, last):
            return {}
        totals[level["code"]] = Decimal(minimum) + common
    return totals


@dataclass(frozen=True)
class _Contract:
    """What every table of a contract needs.

    Attributes:
        name: Name of the contract, for the report form.
        version: Version of its rules, for the report form.
        checked: ISO date of the last check of the data, ``None`` without one.
        levels: Its levels, in the order of the page.
    """

    name: str
    version: str
    checked: str | None
    levels: list[dict[str, Any]]


def _report_link(
    contract: _Contract, code: str, amounts: list[tuple[str, str | None]]
) -> str:
    """Return the link to the public form with the facts of a row filled in.

    Returns:
        A Markdown link.
    """
    query = urlencode({
        "template": "wrong-amount.yml",
        "ccnl": contract.name,
        "level": code,
        "shown": "; ".join(
            f"{value} from {start}" for start, value in amounts if value
        ),
        "details": f"contract page, rules {contract.version}",
    })
    return f"[Segnala]({_FORM}?{query})"


def _rise(values: list[str | None]) -> str:
    """Return the last rise of a level.

    Returns:
        The difference between the last two amounts with its sign, or a dash.
    """
    last, before = values[-1], values[-2]
    if last is None or before is None or Decimal(last) == Decimal(before):
        return "-"
    difference = Decimal(last) - Decimal(before)
    return f"{'+' if difference > 0 else ''}{euro(str(difference))}"


def _minimum_row(
    contract: _Contract,
    level: dict[str, Any],
    amounts: list[tuple[str, str | None]],
    *,
    fixed: bool,
    total: Decimal | None,
) -> str:
    values = [value for _, value in amounts]
    cells = [
        f"**{cell(level['code'].replace('_', ' '))}**",
        *(euro(value) for value in values),
    ]
    if len(values) > 1:
        cells.append(_rise(values))
    if fixed:
        common = _common_elements(level, amounts[-1][0])
        cells.append(euro(str(common)) if common else "-")
    if total is not None:
        cells.append(euro(str(total)))
    cells.append(_report_link(contract, level["code"], amounts))
    return f"| {' | '.join(cells)} |"


def _minimum_table(contract: _Contract, tables: dict[str, Periods]) -> list[str]:
    starts = _starts(tables.values(), contract.checked or "9999-12-31")
    levels = [level for level in contract.levels if tables.get(level["code"])]
    if not starts or not levels:
        return []
    fixed = any(_common_elements(level, starts[-1]) for level in levels)
    current = _current(starts, contract.checked)
    totals = (
        _totals(levels, tables, current, starts[-1])
        if fixed and current is not None
        else {}
    )
    header = ["Livello", *(f"Dal {day(start)}" for start in starts)]
    header += [f"Aumento dal {day(starts[-1])}"] if len(starts) > 1 else []
    header += ["Contingenza ed EDR"] if fixed else []
    header += [f"Minimo più contingenza ed EDR dal {day(current)}"] if totals else []
    rows = [
        _minimum_row(
            contract,
            level,
            [(start, _at(tables[level["code"]], start)) for start in starts],
            fixed=fixed,
            total=totals.get(level["code"]),
        )
        for level in levels
    ]
    return [
        f"| {' | '.join([*header, 'Errore?'])} |",
        f"|---|{'---:|' * (len(header) - 1)}---|",
        *rows,
        "",
        *_table_notes(columns=len(starts), fixed=fixed),
    ]


def _current(starts: list[str], checked: str | None) -> str | None:
    """Return the start of the amounts in force at the last check.

    Returns:
        The latest start not after it; ``None`` without a check or such a start.
    """
    if checked is None:
        return None
    return max((start for start in starts if start <= checked), default=None)


def _table_notes(*, columns: int, fixed: bool) -> list[str]:
    """Return the sentences under a table of minimums.

    Returns:
        Which column applies, then what contingenza and EDR are.
    """
    notes = []
    if columns > 1:
        notes += [
            "Vale la colonna «Dal …» con la data più recente già passata.",
            "",
        ]
    if fixed:
        notes += [
            (
                "La paga base del mese è il minimo più contingenza ed EDR."
                " Sono due quote fisse in più: la contingenza e l'elemento"
                " distinto della retribuzione (EDR)."
            ),
            "",
        ]
    return notes


def _base_tables(levels: list[dict[str, Any]]) -> dict[str, Periods]:
    return {
        level["code"]: level["base_salary"]["periods"]
        for level in levels
        if (level.get("base_salary") or {}).get("periods")
    }


def _source_line(tables: dict[str, Periods]) -> list[str]:
    """Return the documents the latest minimums were read from.

    Returns:
        One line, or none when the data cite no document.
    """
    found: dict[str, str] = {}
    for periods in tables.values():
        location = (periods[-1].get("provenance") or {}).get("location") or {}
        document = location.get("source_document") or {}
        title, url = document.get("title"), str(document.get("url") or "")
        if not title:
            continue
        page = f", p. {location['page']}" if location.get("page") else ""
        public = url.startswith(("http://", "https://"))
        found.setdefault(
            title, f"[{title}]({url}){page}" if public else f"{title}{page}"
        )
    return [f"**Fonte dei minimi:** {'; '.join(found.values())}.", ""] if found else []


def minimum_lines(data: dict[str, Any]) -> list[str]:
    """Return the minimum of each level, by the date it starts from.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    levels = _ordered(data["levels"])
    reviews = (data.get("verification") or {}).get("reviews") or [{}]
    contract = _Contract(
        name=data["meta"]["name"],
        version=(data.get("ruleset") or {}).get("version") or "-",
        checked=reviews[-1].get("date"),
        levels=levels,
    )
    lines = [
        "## Minimo per livello",
        "",
        (
            "Gli importi sono mensili, a tempo pieno e lordi (prima di tasse e"
            " contributi)."
        ),
        "",
    ]
    lines.extend(_minimum_table(contract, _base_tables(levels)))
    for sector in sorted({
        sector
        for level in levels
        for sector in level.get("base_salary_by_subsector") or {}
    }):
        words = sector.replace("_", " ")
        own = {
            level["code"]: level["base_salary_by_subsector"][sector]["periods"]
            for level in levels
            if sector in (level.get("base_salary_by_subsector") or {})
        }
        table = _minimum_table(replace(contract, name=f"{contract.name}, {words}"), own)
        lines.append(f'??? note "Minimi del settore: {words}"')
        lines.extend(f"    {line}".rstrip() for line in table)
    return lines


def minimum_notes(data: dict[str, Any]) -> list[str]:
    """Return what completes the minimums, in closed blocks.

    Returns:
        Markdown lines: the hourly pay, then the source of the amounts.
    """
    divisor = data["parameters"]["hourly_divisor"]["periods"][-1]["value"]
    lines = collapsed(
        "Paga oraria",
        [
            (
                "Per avere la paga di un'ora si divide la paga del mese per"
                f" {str(divisor).replace('.', ',')}."
            )
        ],
    )
    notes = _source_line(_base_tables(_ordered(data["levels"])))
    if any(level.get("base_salary_by_cohort") for level in data["levels"]):
        notes.append(
            "Per chi è stato assunto prima di una certa data alcuni livelli"
            " hanno un minimo diverso: è nel file dei dati, collegato dal"
            " registro tecnico."
        )
    if notes:
        lines.extend(collapsed("Da dove vengono i minimi", notes))
    return lines


def seniority_lines(parameters: dict[str, Any]) -> list[str]:
    """Return the seniority raises of each level.

    Returns:
        Markdown lines; none when the contract has no raises.
    """
    raises = parameters.get("seniority_increments") or {}
    amounts = raises.get("amount_by_level") or {}
    if not amounts:
        return []
    cadence, maximum = raises.get("cadence_months"), raises.get("maximum_count")
    rule = []
    if cadence:
        rule.append(f"uno scatto ogni {cadence} mesi")
    if maximum:
        rule.append(f"al massimo {maximum}")
    lines = ["## Scatti di anzianità", ""]
    if rule:
        lines.extend([f"{', '.join(rule).capitalize()}.", ""])
    lines.extend([
        "Lo scatto è un aumento che arriva con gli anni nella stessa azienda.",
        "",
    ])
    lines.extend(["| Livello | Scatto al mese | Dal |", "|---|---:|---|"])
    for code, value in amounts.items():
        periods = value.get("periods", []) if isinstance(value, dict) else []
        last = periods[-1] if periods else {}
        amount = last.get("value") or last.get("amount") if periods else str(value)
        lines.append(
            f"| **{cell(code)}** | {euro(amount)} | {day(last.get('valid_from'))} |"
        )
    return [*lines, ""]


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
    for track in tracks:
        name = str(track.get("name") or track.get("type", "")).replace("_", " ")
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
        lines.extend(collapsed(f"{final} {', '.join(levels) or '-'}: {name}", phases))
    return collapsed("Apprendistato: la paga di chi impara il lavoro", lines)
