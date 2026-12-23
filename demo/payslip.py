# ruff: file-ignore[implicit-namespace-package]
"""Read a payslip in the browser and keep only typed, minimal fields.

The page extracts the text of a PDF with pdf.js and passes it here, in
Pyodide: nothing leaves the browser.  :func:`read_payslip` returns what it
found, each field with the text it was read from (shown to the visitor
only), and the kinds of personal data it saw and dropped.  :func:`payload`
turns the fields the visitor confirmed into the minimal case that may be
sent: numbers, a year-month and codes from closed lists, never text read
from the payslip, so no name can reach it even when the reading is wrong.
:func:`compare_payslip` runs the engine on the same facts.
"""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

#: Version of the payload a sent case follows.
SCHEMA_VERSION = "1"
#: Codes a pay element of the payslip is mapped to, by the words of its label.
ELEMENT_CODES: dict[str, tuple[str, ...]] = {
    "base_salary": (
        "paga base",
        "minimo tabellare",
        "minimo contrattuale",
        "stipendio",
    ),
    "contingenza": ("contingenza",),
    "seniority": ("scatti", "anzianita"),
    "superminimo": ("superminimo",),
    "edr": ("e.d.r", "edr", "elemento distinto"),
    "overtime": ("straordinari", "lavoro straordinario"),
    "holiday": ("festivit",),
    "leave": ("ferie", "permessi", "rol"),
    "thirteenth": ("tredicesima", "13a", "13^"),
    "fourteenth": ("quattordicesima", "14a", "14^"),
    "allowance": ("indennit",),
    "bonus": ("premio", "una tantum", "bonus"),
}
#: Words of a pay element that reveal health, union membership or a court
#: order (GDPR art. 9; Garante, docweb 1063659 on "pignoramento"): the
#: element is dropped, not even sent as ``other``.
SENSITIVE = (
    "malattia",
    "infortun",
    "maternit",
    "paternit",
    "parental",
    "104",
    "sindacal",
    "pignorament",
    "cessione del quinto",
    "trattenuta giudiziaria",
)
#: Payroll software, by a name printed on the payslip.
SOFTWARE = (
    "zucchetti",
    "teamsystem",
    "inaz",
    "adp",
    "paghe web",
    "pagheopen",
    "sistemi",
)
#: Region codes by the name a payslip prints for the addizionale regionale.
REGIONS = {
    "abruzzo": "IT-65",
    "basilicata": "IT-77",
    "calabria": "IT-78",
    "campania": "IT-72",
    "emilia": "IT-45",
    "friuli": "IT-36",
    "lazio": "IT-62",
    "liguria": "IT-42",
    "lombardia": "IT-25",
    "marche": "IT-57",
    "molise": "IT-67",
    "piemonte": "IT-21",
    "puglia": "IT-75",
    "sardegna": "IT-88",
    "sicilia": "IT-82",
    "toscana": "IT-52",
    "trentino": "IT-32",
    "umbria": "IT-55",
    "valle d": "IT-23",
    "veneto": "IT-34",
}
_MONTHS = (
    "gennaio",
    "febbraio",
    "marzo",
    "aprile",
    "maggio",
    "giugno",
    "luglio",
    "agosto",
    "settembre",
    "ottobre",
    "novembre",
    "dicembre",
)
_AMOUNT = r"(-?\d{1,3}(?:\.\d{3})*,\d{2}|-?\d+,\d{2}|-?\d+\.\d{2})"
#: Totals of the payslip: field, then the labels that introduce it.
_TOTALS: dict[str, tuple[str, ...]] = {
    "gross": ("totale competenze", "retribuzione lorda", "totale lordo", "lordo"),
    "inps_base": (
        "imponibile inps",
        "imponibile previdenziale",
        "imponibile contributivo",
    ),
    "employee_contributions": (
        "contributi inps",
        "ritenute previdenziali",
        "contributi previdenziali",
        "contributo ivs",
        "totale contributi",
    ),
    "irpef_taxable": ("imponibile irpef", "imponibile fiscale"),
    "irpef": ("irpef netta", "ritenute irpef", "irpef trattenuta", "ritenuta irpef"),
    "regional_surtax": ("addizionale regionale", "add. regionale", "add.le reg"),
    "municipal_surtax": ("addizionale comunale", "add. comunale", "add.le com"),
    "net": (
        "netto del mese",
        "netto in busta",
        "netto a pagare",
        "netto busta",
        "netto",
    ),
    "tfr": ("quota tfr", "tfr del mese", "tfr maturato"),
}
#: Labels of no total that share a row or a word with one: they end the
#: amount of the label before them and are never read as a total.
_OTHER_LABELS = (
    "netto irpef",
    "netto fiscale",
    "progressivo",
    "progressivi",
    "progr.",
    "anno precedente",
)
#: Words of the row that states the month the payslip pays.
_PERIOD_WORDS = re.compile(r"\b(?:periodo|mese|competenza|retribuzione)\b")
#: Words of a row whose month is not the one paid: a conguaglio, arrears,
#: the progressives of the year, a hire or a due date.
_OTHER_MONTH_WORDS = re.compile(
    r"conguagl|arretrat|progressiv|assunzion|scadenz|nascita|cessazion"
)
#: Personal data the reading drops, by kind, with a pattern that finds it.
_PERSONAL: dict[str, re.Pattern[str]] = {
    "tax_code": re.compile(r"\b[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]\b"),
    "iban": re.compile(r"\bIT\d{2}[A-Z]\d{10}[0-9A-Z]{12}\b"),
    "vat_number": re.compile(r"\b(?:P\.?\s?IVA|partita iva)\W*\d{11}\b", re.IGNORECASE),
    "name": re.compile(
        r"(?:dipendente|cognome e nome|nominativo)\s*:?\s*\S+", re.IGNORECASE
    ),
    "employer": re.compile(
        r"(?:azienda|ragione sociale|datore di lavoro)\s*:?\s*\S+", re.IGNORECASE
    ),
    "address": re.compile(r"\b(?:via|viale|piazza|corso)\s+\w+", re.IGNORECASE),
    "inps_position": re.compile(
        r"(?:matricola inps|posizione inps|pat inail)\W*\d+", re.IGNORECASE
    ),
}


def _amount(text: str) -> Decimal | None:
    """Return an Italian amount ("1.234,56") as a Decimal.

    Returns:
        The amount, ``None`` when ``text`` is not one.
    """
    raw = text.strip()
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    try:
        return Decimal(raw)
    except InvalidOperation:
        return None


@dataclass
class Reading:
    """What the reading found, for the summary the visitor confirms.

    Attributes:
        fields: Typed value of each field found.
        sources: The line each field was read from, shown to the visitor only.
        elements: Pay elements, code and amount.
        discarded: Kinds of personal data seen and dropped.
        unsure: Fields the text gives two different values of: left empty,
            for the visitor to fill in.
    """

    fields: dict[str, Any] = field(default_factory=dict)
    sources: dict[str, str] = field(default_factory=dict)
    elements: list[dict[str, str]] = field(default_factory=list)
    discarded: list[str] = field(default_factory=list)
    unsure: list[str] = field(default_factory=list)

    def found(self, name: str, value: object, line: str) -> None:
        """Record ``value`` for ``name`` unless already found."""
        if name not in self.fields and value is not None:
            self.fields[name] = value
            self.sources[name] = line.strip()


def _normal(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).replace("à", "a").replace("è", "e")


def _labels(low: str) -> list[tuple[int, int, str | None, int]]:
    """Return the labels of a row, longest first where two overlap.

    Returns:
        ``(start, end, field, rank)`` of each label kept, by position:
        ``field`` is ``None`` for a label of no total, ``rank`` the place of
        the label in its field's list (0 the most specific).
    """
    found = [
        (match.start(), match.end(), name, rank)
        for name, labels in (
            *_TOTALS.items(),
            *((None, (label,)) for label in _OTHER_LABELS),
        )
        for rank, label in enumerate(labels)
        for match in re.finditer(rf"(?<![a-z]){re.escape(label)}(?![a-z])", low)
    ]
    kept: list[tuple[int, int, str | None, int]] = []
    for label in sorted(found, key=lambda f: (f[0], f[0] - f[1])):
        if not kept or label[0] >= kept[-1][1]:
            kept.append(label)
    return kept


def _totals(lines: list[str], reading: Reading) -> None:
    """Read each total from the amount that follows its label.

    The amount of a label is the first one after it and before the next
    label of the row, so two totals on one row (gross and net, the two
    surtaxes, a total and its yearly progressive) keep their own.  The
    most specific label of a field wins ("netto a pagare" over "netto");
    two different amounts under labels of the same rank leave the field
    for the visitor to fill in.
    """
    candidates: dict[str, list[tuple[int, Decimal, str]]] = {}
    for line in lines:
        low = _normal(line)
        labels = _labels(low)
        for index, (_, end, name, rank) in enumerate(labels):
            if name is None:
                continue
            stop = labels[index + 1][0] if index + 1 < len(labels) else len(low)
            amount = re.search(_AMOUNT, low[end:stop])
            value = None if amount is None else _amount(amount.group(1))
            if value is not None:
                candidates.setdefault(name, []).append((rank, value, line))
    for name, found in candidates.items():
        best = min(rank for rank, _, _ in found)
        values = {value: line for rank, value, line in found if rank == best}
        if len(values) == 1:
            ((value, line),) = values.items()
            reading.found(name, str(value), line)
        else:
            reading.unsure.append(name)


def _competence(lines: list[str]) -> tuple[tuple[int, int], str] | None:
    """Return the month the payslip pays and the row that states it.

    A row with "periodo", "mese", "competenza" or "retribuzione" outranks
    one that only names a month; a row of a conguaglio, of arrears, of the
    progressives, of a hire or a due date never states it.  Two different
    months of the same rank leave it for the visitor.

    Returns:
        ``((year, month), row)``, ``None`` when no row or two rows of the
        same rank with different months state it.
    """
    ranked: list[tuple[int, tuple[int, int], str]] = []
    for line in lines:
        low = _normal(line)
        if _OTHER_MONTH_WORDS.search(low):
            continue
        labelled = bool(_PERIOD_WORDS.search(low))
        months = [
            (int(match.group(1)), index)
            for index, name in enumerate(_MONTHS, start=1)
            for match in re.finditer(rf"\b{name}\s+(20\d\d)\b", low)
        ]
        if labelled:
            months += [
                (int(match.group(2)), int(match.group(1)))
                for match in re.finditer(r"\b(0?[1-9]|1[0-2])[/-](20\d\d)\b", low)
            ]
        ranked += [(0 if labelled else 1, month, line) for month in months]
    if not ranked:
        return None
    best = min(rank for rank, _, _ in ranked)
    months = {month: line for rank, month, line in ranked if rank == best}
    if len(months) != 1:
        return None
    ((month, line),) = months.items()
    return month, line


def _hire(text: str) -> date | None:
    match = re.search(
        r"(?:data assunzione|assunt[oa] il|assunzione)\D{0,5}(\d{2})[/.-](\d{2})[/.-](\d{4})",
        text,
        re.IGNORECASE,
    )
    if match is None:
        return None
    day, month, year = (int(g) for g in match.groups())
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _months_on_first(hired: date, competence: tuple[int, int]) -> int:
    """Return the months of service completed on the first of the month.

    The convention of ``SeniorityFact.months_in_month``: a month is complete
    on the day of the month the service started on, so a hire on 15 March
    2024 has 23 months on 1 March 2026 and 24 on 1 April.

    Returns:
        The completed months, at least 0.
    """
    year, month = competence
    months = (year - hired.year) * 12 + month - hired.month
    if hired.day > 1:
        months -= 1
    return max(months, 0)


def _contract_named(low: str) -> str | None:
    if "apprendist" in low:
        return "apprentice"
    if "tempo determinato" in low or "t.d." in low:
        return "fixed_term"
    if "tempo indeterminato" in low or "t.i." in low:
        return "permanent"
    return None


def _category(low: str) -> str | None:
    for name in ("quadro", "impiegato", "operaio"):
        if re.search(rf"\b{name[:-1]}[ao]\b", low):
            return name
    return None


def _elements(lines: list[str], reading: Reading) -> None:
    totals = {label for labels in _TOTALS.values() for label in labels}
    for line in lines:
        low = _normal(line)
        if any(label in low for label in totals):
            continue
        if any(word in low for word in SENSITIVE):
            if (
                re.search(_AMOUNT, line)
                and "sensitive_element" not in reading.discarded
            ):
                reading.discarded.append("sensitive_element")
            continue
        amounts = re.findall(_AMOUNT, line)
        if not amounts:
            continue
        code = next(
            (c for c, words in ELEMENT_CODES.items() if any(w in low for w in words)),
            None,
        )
        if code is not None:
            reading.elements.append({"code": code, "amount": str(_amount(amounts[-1]))})


def read_payslip(text: str, catalog: list[dict[str, str]]) -> dict[str, Any]:
    """Return the fields found in the text of a payslip.

    Args:
        text: Text of the PDF, page after page.
        catalog: The CCNLs, ``{id, name}`` each, to recognise the one named.

    Returns:
        ``fields``, ``sources`` (the line of each field), ``elements``,
        ``discarded`` (kinds of personal data dropped) and ``missing``.
    """
    reading = Reading()
    # pdf.js joins the words of a row with runs of spaces: one space each.
    text = "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines())
    lines = [line for line in text.splitlines() if line]
    low = _normal(text)
    stated = _competence(lines)
    competence = None if stated is None else stated[0]
    if stated is not None:
        (year, month), line = stated
        reading.found("competence", f"{year}-{month:02d}", line)
    _ccnl(lines, catalog, reading)
    for line in lines:
        line_low = _normal(line)
        level = re.search(
            r"\b(?:livello|liv\.?|lv\.?)\s*:?\s*([a-z0-9]{1,6})\b", line_low
        )
        if level:
            reading.found("level", level.group(1).upper(), line)
        part = re.search(
            r"part[- ]?time\D{0,10}(\d{1,3}(?:[.,]\d{1,4})?)\s*%", line_low
        )
        if part:
            percent = Decimal(part.group(1).replace(",", "."))
            reading.found("part_time", str((percent / 100).normalize()), line)
        days = re.search(r"giorni (?:lavorati|retribuiti)\D{0,5}(\d{1,2})\b", line_low)
        if days:
            reading.found("days_worked", days.group(1), line)
        hours = re.search(
            r"ore (?:lavorate|ordinarie)\D{0,5}(\d{1,3}(?:,\d+)?)", line_low
        )
        if hours:
            reading.found("hours_worked", str(_amount(hours.group(1))), line)
        for name, code in REGIONS.items():
            if ("regionale" in line_low or "regione" in line_low) and name in line_low:
                reading.found("region", code, line)
    reading.found("contract", _contract_named(low), "")
    reading.found("category", _category(low), "")
    hired = _hire(text)
    if hired is not None and competence is not None:
        reading.found("seniority_months", str(_months_on_first(hired, competence)), "")
    reading.found("software", next((s for s in SOFTWARE if s in low), None), "")
    _totals(lines, reading)
    _elements(lines, reading)
    reading.discarded += [
        kind for kind, pattern in _PERSONAL.items() if pattern.search(text)
    ]
    if hired is not None:
        reading.discarded.append("hire_date")
    required = ("ccnl", "level", "competence", "gross", "net")
    return {
        "fields": reading.fields,
        "sources": reading.sources,
        "elements": reading.elements,
        "discarded": reading.discarded,
        "missing": [
            *(name for name in required if name not in reading.fields),
            *(name for name in reading.unsure if name not in required),
        ],
    }


def _ccnl(lines: list[str], catalog: list[dict[str, str]], reading: Reading) -> None:
    """Find the CCNL named on the payslip among the bundled ones.

    Each word the line shares with a CCNL counts by how rare it is in the
    catalog, so "Federmeccanica" decides over "Metalmeccanico".
    """
    words = re.compile(r"[a-z]{4,}")
    names = {
        entry["id"]: set(words.findall(_normal(entry["name"] + " " + entry["id"])))
        for entry in catalog
    }
    frequency: dict[str, int] = {}
    for tokens in names.values():
        for token in tokens:
            frequency[token] = frequency.get(token, 0) + 1
    best: dict[str, tuple[float, str]] = {}
    for line in lines:
        low = _normal(line)
        if "ccnl" not in low and "contratto" not in low:
            continue
        stated = set(words.findall(low)) - {
            "ccnl",
            "contratto",
            "collettivo",
            "nazionale",
        }
        for ccnl, tokens in names.items():
            score = round(sum(1 / frequency[token] for token in stated & tokens), 9)
            if score > 0 and score > best.get(ccnl, (0.0, ""))[0]:
                best[ccnl] = (score, line)
    if not best:
        return
    top = max(score for score, _ in best.values())
    leaders = sorted(ccnl for ccnl, (score, _) in best.items() if score == top)
    if len(leaders) > 1:
        reading.unsure.append("ccnl")
        return
    reading.found("ccnl", leaders[0], best[leaders[0]][1])


#: The typed fields of a case and how each is checked.
_NUMBERS = (
    "part_time",
    "seniority_months",
    "days_worked",
    "hours_worked",
    "gross",
    "inps_base",
    "employee_contributions",
    "irpef_taxable",
    "irpef",
    "regional_surtax",
    "municipal_surtax",
    "net",
    "tfr",
)


def payload(fields: dict[str, Any], lists: dict[str, list[str]]) -> dict[str, str]:
    """Return the minimal case of the confirmed fields.

    Every value is a number, a year-month or a member of a closed list:
    ``lists`` gives the CCNL ids, the level codes of the CCNL, the region
    codes; the categories, contracts and element codes are fixed
    here.  A value outside its list is sent as ``other``; a number or a
    year-month that does not parse is left out.

    Returns:
        The flat case, field name to text, with a schema version and a
        random case id.
    """
    closed = {
        "ccnl": lists.get("ccnl", []),
        "level": lists.get("level", []),
        "region": lists.get("region", []),
        "category": ["operaio", "impiegato", "quadro"],
        "contract": ["permanent", "fixed_term", "apprentice"],
    }
    case = {"schema": SCHEMA_VERSION, "case_id": uuid.uuid4().hex}
    for name, allowed in closed.items():
        value = fields.get(name)
        if value is not None:
            case[name] = value if value in allowed else "other"
    competence = str(fields.get("competence", ""))
    if re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", competence):
        case["competence"] = competence
    for name in _NUMBERS:
        value = (_share if name == "part_time" else _number)(fields.get(name))
        if value is not None:
            case[name] = value
    elements = []
    for element in fields.get("elements", [])[:20]:
        code = element.get("code")
        amount = _number(element.get("amount"))
        if amount is not None:
            elements.append(f"{code if code in ELEMENT_CODES else 'other'}:{amount}")
    if elements:
        case["elements"] = ";".join(elements)
    return case


def _number(value: object) -> str | None:
    """Return ``value`` as a plain decimal text, at most 2 places.

    Returns:
        The number, ``None`` when it is not one or out of range.
    """
    if value is None:
        return None
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        return None
    if not number.is_finite() or abs(number) >= Decimal(1_000_000):
        return None
    return str(number.quantize(Decimal("0.01")))


def _share(value: object) -> str | None:
    """Return ``value`` as a part-time share, a decimal text of 4 places.

    A comma reads as the decimal point: ``0,625`` is ``0.625``.  A share the
    engine refuses (0, above 1) is kept: the refusal is the answer.

    Returns:
        The share, ``None`` when it is not a number or out of range.
    """
    if value is None:
        return None
    try:
        share = Decimal(str(value).replace(",", "."))
    except InvalidOperation:
        return None
    if not share.is_finite() or abs(share) >= Decimal(1_000_000):
        return None
    return str(share.quantize(Decimal("0.0001")))


def read_payslip_json(text: str, catalog_json: str) -> str:
    """JSON glue of :func:`read_payslip` for the page.

    Returns:
        The reading as JSON.
    """
    return json.dumps(read_payslip(text, json.loads(catalog_json)))


def payload_json(fields_json: str, lists_json: str) -> str:
    """JSON glue of :func:`payload` for the page.

    Returns:
        The case as JSON.
    """
    return json.dumps(payload(json.loads(fields_json), json.loads(lists_json)))


def _provider_totals(case: dict[str, str]) -> dict[str, Decimal]:
    """Return the payslip totals the engine can be compared on.

    Returns:
        Gross, employee contributions, tax (IRPEF and surtaxes) and net, in
        the order of the payslip, each when the case states it.
    """
    totals = {
        name: Decimal(case[key])
        for name, key in (
            ("gross", "gross"),
            ("employee_contributions", "employee_contributions"),
        )
        if key in case
    }
    taxes = [
        Decimal(case[k])
        for k in ("irpef", "regional_surtax", "municipal_surtax")
        if k in case
    ]
    if "irpef" in case:
        totals["tax"] = sum(taxes, Decimal(0))
    if "net" in case:
        totals["net"] = Decimal(case["net"])
    return totals


def _assumptions(case: dict[str, Any]) -> list[dict[str, str]]:
    """Return what the run of a case takes from the payslip and what it assumes.

    Returns:
        One ``{field, value, source}`` per fact, ``source`` ``payslip`` or
        ``assumed``.
    """

    def fact(field: str, key: str, default: str) -> dict[str, str]:
        stated = case.get(key)
        source = "assumed" if stated in (None, "") else "payslip"
        return {"field": field, "value": str(stated or default), "source": source}

    facts = [
        {"field": "headcount", "value": "15", "source": "assumed"},
        {"field": "full_time_hours", "value": "40", "source": "assumed"},
        {"field": "payment_day", "value": "27", "source": "assumed"},
        fact("contract", "contract", "permanent"),
        fact("part_time", "part_time", "1"),
        fact("seniority_months", "seniority_months", "0"),
    ]
    if case.get("contract") == "apprentice":
        months = case.get("seniority_months") or "0"
        facts.append({
            "field": "apprentice_months",
            "value": str(months),
            "source": "seniority_months",
        })
    return facts


def compare_payslip(case_json: str) -> str:
    """Run the engine on the facts of a case and compare its totals.

    The payslip does not state everything a run needs.  The run assumes an
    employer of 15, a full time of 40 hours, payment on the 27th and, when
    the payslip does not say, a permanent contract, full time and zero
    months of seniority; an apprentice's months of training are the months
    of seniority read.  ``assumptions`` lists each, with ``source``
    ``payslip`` (read, a zero included) or ``assumed``.  The comune, the
    family and the months before are not on it: the run carries their
    blockers, and the comparison is an indication, not a check.

    Returns:
        JSON ``{totals: [{total, payslip, engine, delta}], blockers,
        assumptions}``; ``{error, detail, assumptions}`` when the engine
        refuses the facts (``error`` names its exception); ``{error}`` alone,
        ``missing_facts`` or ``no_totals``, when there is nothing to compare.
    """
    from ccnl_engine import (  # noqa: PLC0415
        EmployerProfile,
        Employment,
        Headcount,
        PayrollEngine,
        PayrollRun,
        PeriodFacts,
        PeriodInput,
    )
    from ccnl_engine.inputs import (  # noqa: PLC0415
        Apprentice,
        FixedTerm,
        Permanent,
        SeniorityFact,
        SenioritySource,
        WeeklyHours,
        WorkerCategory,
    )
    from ccnl_engine.results import compare_totals  # noqa: PLC0415

    case = json.loads(case_json)
    if not {"ccnl", "level", "competence"} <= case.keys() or "other" in (
        case["ccnl"],
        case["level"],
    ):
        return json.dumps({"error": "missing_facts"})
    totals = _provider_totals(case)
    if not totals:
        return json.dumps({"error": "no_totals"})
    year, month = (int(part) for part in case["competence"].split("-"))
    assumptions = _assumptions(case)
    # A value the engine refuses (a part-time share of 0, a level of
    # another CCNL) is an answer for the page, never an exception.
    try:
        months = int(Decimal(case.get("seniority_months", "0")))
        kind = case.get("contract")
        contract: Permanent | FixedTerm | Apprentice = Permanent()
        if kind == "fixed_term":
            contract = FixedTerm()
        elif kind == "apprentice":
            contract = Apprentice(months)
        share = Decimal(case.get("part_time", "1"))
        full = WeeklyHours(Decimal(40))
        category = case.get("category")
        request = PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=case["ccnl"],
                level_code=case["level"],
                contract_type=contract,
                category=None
                if category in (None, "other")
                else WorkerCategory(category),
                weekly_hours=WeeklyHours(Decimal(40) * share),
                full_time_weekly_hours=full,
                seniority=SeniorityFact(
                    months=months,
                    as_of=date(year, month, 1),
                    source=SenioritySource.PAYSLIP,
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(15)),
            facts=PeriodFacts(
                regione=case.get("region") if case.get("region") != "other" else None
            ),
        )
        result = PayrollEngine.bundled().calculate_period(request)
    except Exception as error:  # noqa: BLE001 - the page shows why the run stopped
        return json.dumps({
            "error": type(error).__name__,
            "detail": str(error),
            "assumptions": assumptions,
        })
    comparison = compare_totals(result, totals, tolerance=Decimal("0.01"))
    return json.dumps({
        "totals": [
            {
                "total": d.total,
                "payslip": str(d.expected),
                "engine": str(d.engine),
                "delta": str(d.difference),
            }
            for d in comparison.differences
        ],
        "blockers": [
            {"code": str(b.code), "detail": b.detail} for b in result.blockers
        ],
        "assumptions": assumptions,
    })
