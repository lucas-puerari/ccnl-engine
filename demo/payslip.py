# ruff: file-ignore[implicit-namespace-package]
"""Read a payslip in the browser and keep only typed, minimal fields.

The page extracts the words of a PDF with pdf.js, each with its place, and
passes them here, in Pyodide: nothing leaves the browser.  Payroll software
prints a value beside its label or, more often, in the row below it:
:func:`_below` pairs the two by column.  :func:`read_payslip` returns what it
found, each field with the text it was read from (shown to the visitor
only), and the kinds of personal data it saw and dropped.  :func:`payload`
turns the fields the visitor confirmed into the minimal case that may be
sent: numbers, a year-month and codes from closed lists, never text read
from the payslip, so no name can reach it even when the reading is wrong.
:func:`compare_payslip` runs the engine on the same facts.
"""

from __future__ import annotations

import json
import operator
import re
import unicodedata
import uuid
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any, NamedTuple

#: Version of the payload a sent case follows.
SCHEMA_VERSION = "1"
#: Codes a pay element of the payslip is mapped to, by the words of its label.
ELEMENT_CODES: dict[str, tuple[str, ...]] = {
    "base_salary": (
        "paga base",
        "retribuzione ordinaria",
        "lavoro ordinario",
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
    "sindacal",
    "pignorament",
    "cessione del quinto",
    "trattenuta giudiziaria",
)
#: Law 104/1992 (assistance to a disabled relative), never an amount (104,20).
_LAW_104 = re.compile(r"(?<!\d)(?<!\d[.,])104(?!\d|[.,]\d)")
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
#: An amount has two decimals: 30,000 is a quantity, 9,34185 a unit rate.  Some
#: software prints the minus after the digits.
_AMOUNT = (
    r"(?<![\d.,])(-?(?:\d{1,3}(?:\.\d{3})+,\d{2}|\d+,\d{2}|\d+\.\d{2})(?!\d)(?!\s?%)-?)"
)
#: Totals of the payslip: field, then the labels that introduce it.
_TOTALS: dict[str, tuple[str, ...]] = {
    "gross": (
        "totale competenze",
        "tot. competenze",
        "retribuzione lorda",
        "tot retrib lorda",
        "totale lordo",
        "lordo",
    ),
    "inps_base": (
        "imponibile inps",
        "imponibile previdenziale",
        "imponibile contributivo",
        "impon. previdenz",
        "imponibile contrib",
    ),
    "employee_contributions": (
        "contributi inps",
        "ritenute previdenziali",
        "contributi previdenziali",
        "tot. ctr. previd",
        "contributo ivs",
        "totale contributi",
    ),
    "irpef_taxable": ("imponibile irpef", "imponibile fiscale", "impon. fiscale"),
    "irpef": (
        "irpef netta",
        "ritenute irpef",
        "irpef trattenuta",
        "ritenuta irpef",
        "totale irpef mese",
    ),
    "regional_surtax": (
        "addizionale regionale",
        "add. regionale",
        "add.le reg",
        "addiz. region",
    ),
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


#: Labels, other than the totals, whose value a payslip prints below them.
_FACT_LABELS = re.compile(
    r"\bliv(?:ello|\.|\b)|part[- ]?time|p\. ?time|\b(?:gg|giorni)\b|\bore\b"
    r"|assunz|\bccnl\b|\bcontratto\b|\bmese\b|\bperiodo\b|\bcompetenza\b"
)
_CONTRACT_LABEL = re.compile(r"\bccnl\b|\bcontratto\b")
#: How far below its label a value may stand, in points.
_COLUMN_REACH = 40.0
#: Words closer than this share of their height belong to one cell.
_WORD_GAP = 0.7
#: Rows closer than this, in points, are one.
_ROW_GAP = 2.0
#: A row with more amounts than this is a table of leave or of totals.
_MOST_AMOUNTS = 4
#: A row with more cells than this is the calendar, below the pay items.
_CALENDAR_CELLS = 20


class Cell(NamedTuple):
    """Words printed together, with their left and right ends in points."""

    left: float
    right: float
    text: str


class Row(NamedTuple):
    """The cells of one line of a page, from left to right."""

    page: int
    top: float
    cells: tuple[Cell, ...]

    @property
    def text(self) -> str:
        """The row as one line of text."""
        return " ".join(cell.text for cell in self.cells)

    @property
    def is_header(self) -> bool:
        """Whether every cell is words: a row of labels, with no value.

        A label may hold a figure (``IMPOSTA SOSTITUTIVA 10%``); a value
        starts or ends with one.
        """
        return not any(re.search(r"^\W*\d|\d-?$", cell.text) for cell in self.cells)


def _joined(words: list[tuple[float, float, float, str]]) -> tuple[Cell, ...]:
    """Join the words of a row that stand a space apart.

    Args:
        words: ``(left, right, height, text)`` of each word.

    Returns:
        The cells, from left to right; a word printed twice in one place
        (a false bold) counts once.
    """
    cells: list[Cell] = []
    before = (float("-inf"), "")
    for left, right, height, text in sorted(words):
        if text == before[1] and left - before[0] < 1:
            continue
        before = (left, text)
        last = cells[-1] if cells else None
        gap = left - last.right if last else 0.0
        if last and gap <= _WORD_GAP * (height or 8.0):
            space = " " if gap > 0.1 * (height or 8.0) else ""
            cells[-1] = Cell(
                last.left, max(right, last.right), last.text + space + text
            )
        else:
            cells.append(Cell(left, right, text))
    return tuple(cells)


def rows_of_words(
    words: list[tuple[int, float, float, float, float, str]],
) -> list[Row]:
    """Return the rows of a PDF from its words.

    Args:
        words: ``(page, top, left, right, height, text)`` of each word, the
            distances in points from the top left corner of the page.

    Returns:
        The rows, page after page and from top to bottom.
    """
    rows: list[Row] = []
    line: list[tuple[float, float, float, str]] = []
    place: tuple[int, float] | None = None
    for page, top, left, right, height, text in sorted(
        words, key=operator.itemgetter(0, 1, 2)
    ):
        if place is None or page != place[0] or top - place[1] > _ROW_GAP:
            if place is not None:
                rows.append(Row(*place, _joined(line)))
            place, line = (page, top), []
        line.append((left, right, height, re.sub(r"\s+", " ", text).strip()))
    if place is not None:
        rows.append(Row(*place, _joined(line)))
    return rows


def rows_of_text(text: str) -> list[Row]:
    """Return the rows of a plain text: two spaces or more divide the cells.

    Returns:
        The rows, a character taken as a point.
    """
    return [
        Row(
            1,
            index * 10.0,
            tuple(
                Cell(float(m.start()), float(m.end()), m.group())
                for m in re.finditer(r"\S+(?:\s\S+)*", line)
            ),
        )
        for index, line in enumerate(text.splitlines())
        if line.strip()
    ]


def _below(rows: list[Row]) -> list[str]:
    """Return a line ``label value`` for each value printed below its label.

    A row of words alone is a row of labels.  The column of a label goes from
    its left end to the next label, since amounts are aligned to the right.
    The first cell found there is its value; another label ends the search.

    Returns:
        One line for each pair, as if the value stood beside the label.
    """
    pairs: list[str] = []
    for index, row in enumerate(rows):
        if not row.is_header:
            continue
        ends = [cell.left for cell in row.cells[1:]] + [float("inf")]
        for label, end in zip(row.cells, ends, strict=True):
            low = _normal(label.text)
            if not (_FACT_LABELS.search(low) or any(f[2] for f in _labels(low))):
                continue
            value = _first_below(rows[index + 1 :], row, label, end)
            total = any(f[2] for f in _labels(low))
            if value is not None and (not total or _is_amount(value)):
                pairs.append(f"{label.text} {value}")
    return pairs


def _is_amount(text: str) -> bool:
    return bool(re.fullmatch(rf"(?:\u20ac\s?)?{_AMOUNT}\s?\u20ac?", text))


def _first_below(rows: list[Row], header: Row, label: Cell, end: float) -> str | None:
    """Return the text of the first cell below ``label``, before ``end``.

    Returns:
        ``None`` when the column is empty or meets another row of labels.
    """
    for row in rows:
        if row.page != header.page or row.top - header.top > _COLUMN_REACH:
            return None
        cell = next(
            (
                c
                for c in row.cells
                if c.right > label.left and (c.left + c.right) / 2 < end
            ),
            None,
        )
        if cell is not None and row.is_header and cell.left > label.right:
            # A label of its own between the two: the column ends there.
            end = cell.left
        elif cell is not None:
            words = row.is_header and not _CONTRACT_LABEL.search(_normal(label.text))
            return None if words else cell.text
    return None


def _amount(text: str) -> Decimal | None:
    """Return an Italian amount ("1.234,56") as a Decimal.

    Returns:
        The amount, ``None`` when ``text`` is not one.
    """
    raw = text.strip()
    if raw.endswith("-"):
        raw = "-" + raw.strip("-")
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
    plain = unicodedata.normalize("NFKD", text.lower())
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", plain)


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
            for match in re.finditer(
                rf"\b(?:{name}|{name[:3]}\.?)[\s/-]+(20\d\d)\b", low
            )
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


def _hire(lines: list[str]) -> date | None:
    match = next(
        filter(
            None,
            (
                re.search(
                    r"(?:assunt[oa] il|assunzione|data assunz\.?)"
                    r"[^\d\n]{0,5}(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})",
                    line,
                    re.IGNORECASE,
                )
                for line in lines
            ),
        ),
        None,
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
    if re.search(r"\b(?:apprendista\b|appr\.)|apprendistato professionali", low):
        return "apprentice"
    if "tempo determinato" in low or re.search(r"\bt\.d\.", low):
        return "fixed_term"
    if "tempo indeterminato" in low or re.search(r"\bt\.i\.", low):
        return "permanent"
    return None


def _category(low: str) -> str | None:
    """Return the category the text names.

    Returns:
        The category, ``None`` when the text names none or two.
    """
    named = [
        name
        for name in ("quadro", "impiegato", "operaio")
        if re.search(rf"\b{name[:-1]}[ao]\b", low)
    ]
    return named[0] if len(named) == 1 else None


#: A level as the CCNLs write it: 4, 4S, C3, IV, Q1, 2bis; never a word.
_LEVEL = (
    r"(\d{1,2}[\^\u00b0o]?\s?(?:bis|super|s|a|b|q)?|[a-z]{1,2}\d[a-z]?|[a-hq]s?"
    r"|x|ix|iv|v?i{1,3}|vi{0,3}|quadr[oi])"
)
_LEVEL_AFTER = re.compile(rf"\bliv(?:ello|\.|\b)?\.?\s*:?\s*{_LEVEL}(?![a-z0-9.,/])")
_LEVEL_BEFORE = re.compile(rf"(?<![a-z0-9.,/]){_LEVEL}\s*(?:livello|liv\.)")


def _level(low: str) -> str | None:
    """Return the level a row names, as in ``livello 4`` or ``2\u00b0 livello``.

    Returns:
        The level as printed, in capitals and without its ordinal sign.
    """
    match = _LEVEL_AFTER.search(low) or _LEVEL_BEFORE.search(low)
    if match is None:
        return None
    return re.sub(r"[\s\^\u00b0]|(?<=\d)o$", "", match.group(1)).upper()


#: Roman numbers a payslip may print for an arabic level, and the reverse.
_ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")


def match_level(raw: str, codes: list[str]) -> str | None:
    """Return the level code of a CCNL a payslip writes in its own way.

    ``04`` is ``4``, ``IV`` is ``4`` where the CCNL counts in arabic and the
    other way round, ``4SUPER`` is ``4S``, ``QUADRO`` is ``Q``.

    Returns:
        The code, ``None`` when none or more than one answers to ``raw``.
    """
    plain = raw.upper().lstrip("0").replace("SUPER", "S")
    names = {plain, "Q" if plain.startswith("QUADR") else plain}
    if plain in _ROMAN:
        names.add(str(_ROMAN.index(plain) + 1))
    if plain.isdigit() and 0 < int(plain) <= len(_ROMAN):
        names.add(_ROMAN[int(plain) - 1])
    exact = [code for code in codes if code.upper() == plain]
    found = exact or [code for code in codes if code.upper() in names]
    return found[0] if len(found) == 1 else None


def _share_stated(low: str) -> str | None:
    """Return the part-time share a row states as a percentage.

    Returns:
        The share, 1 for a full time, ``None`` when the row states none.
    """
    match = re.search(
        r"(?:part[- ]?time|p\. ?time)\D{0,10}(\d{1,3}(?:[.,]\d{1,4})?)(?!\d)", low
    )
    if match is None or "%" not in low:
        return None
    share = Decimal(match.group(1).replace(",", ".")) / 100
    return format(share.normalize(), "f") if 0 < share <= 1 else None


def _pay_column(rows: list[Row]) -> tuple[int, float] | None:
    """Return where the pay items start: their header row and its first column.

    Returns:
        The index of the row that heads the columns of the amounts due and
        withheld, and the left end of the first of the two; ``None`` when
        the payslip has no such table.
    """
    for index, row in enumerate(rows):
        heads = [
            cell.left
            for cell in row.cells
            if re.fullmatch(r"competenz[ea]|trattenut[ae]", _normal(cell.text))
        ]
        if row.is_header and len(heads) > 1:
            return index, min(heads)
    return None


def _paid(row: Row, column: float) -> str | None:
    """Return the amount a row pays or withholds, right of ``column``.

    Returns:
        The last amount of the row, ``None`` when it has none.
    """
    amounts = [
        match.group(1)
        for cell in row.cells
        if cell.right > column
        for match in re.finditer(_AMOUNT, cell.text)
    ]
    return amounts[-1] if amounts else None


def _elements(rows: list[Row], reading: Reading) -> None:
    """Read the pay items: a known word and the amount of its row.

    Where the payslip has columns for what is due and withheld, a number
    outside them is a quantity or a rate.  A row of many amounts is a
    calendar or a table of leave.
    """
    table = _pay_column(rows)
    start, column = table or (0, 0.0)
    totals = {label for labels in _TOTALS.values() for label in labels}
    for row in rows[start:]:
        if table and len(row.cells) > _CALENDAR_CELLS:
            break
        low = _normal(row.text)
        amount = _paid(row, column)
        if amount is None or any(label in low for label in totals):
            continue
        if len(re.findall(_AMOUNT, row.text)) > _MOST_AMOUNTS:
            continue
        if any(word in low for word in SENSITIVE) or _LAW_104.search(low):
            if "sensitive_element" not in reading.discarded:
                reading.discarded.append("sensitive_element")
            continue
        code = next(
            (
                c
                for c, words in ELEMENT_CODES.items()
                if any(re.search(rf"(?<![a-z0-9]){re.escape(w)}", low) for w in words)
            ),
            None,
        )
        if code is not None:
            reading.elements.append({"code": code, "amount": str(_amount(amount))})


#: Days and hours, the worked ones before the paid ones.
_COUNTS = (
    ("days_worked", r"\b(?:giorni|gg\.?) lavorati\D{0,5}(\d{1,2})\b"),
    ("days_worked", r"\b(?:giorni|gg\.?) retribuiti\D{0,5}(\d{1,2})\b"),
    ("hours_worked", r"\bore (?:lavorate|ordinarie)\D{0,5}(\d{1,3}(?:,\d+)?)"),
)


def _contract_facts(lines: list[str], reading: Reading) -> None:
    """Read the level, the share, the days, the hours and the region."""
    for line in lines:
        low = _normal(line)
        reading.found("level", _level(low), line)
        reading.found("part_time", _share_stated(low), line)
        for name, code in REGIONS.items():
            if ("regionale" in low or "regione" in low) and name in low:
                reading.found("region", code, line)
    for name, pattern in _COUNTS:
        for line in lines:
            match = re.search(pattern, _normal(line))
            if match:
                reading.found(name, str(_amount(match.group(1))), line)


def read_payslip(rows: list[Row], catalog: list[dict[str, str]]) -> dict[str, Any]:
    """Return the fields found in the rows of a payslip.

    Args:
        rows: Rows of the PDF, page after page (:func:`rows_of_words`).
        catalog: The CCNLs, ``{id, name}`` each, to recognise the one named.

    Returns:
        ``fields``, ``sources`` (the line of each field), ``elements``,
        ``discarded`` (kinds of personal data dropped) and ``missing``.
    """
    reading = Reading()
    printed = [re.sub(r"\s+", " ", row.text) for row in rows]
    lines = printed + _below(rows)
    text = "\n".join(lines)
    low = _normal(text)
    stated = _competence(lines)
    competence = None if stated is None else stated[0]
    if stated is not None:
        (year, month), line = stated
        reading.found("competence", f"{year}-{month:02d}", line)
    _ccnl(lines, catalog, reading)
    _contract_facts(lines, reading)
    reading.found("contract", _contract_named(low), "")
    reading.found("category", _category(low), "")
    hired = _hire(lines)
    if hired is not None and competence is not None:
        reading.found("seniority_months", str(_months_on_first(hired, competence)), "")
    software = (s for s in SOFTWARE if re.search(rf"\b{re.escape(s)}\b", low))
    reading.found("software", next(software, None), "")
    _totals(lines, reading)
    _elements(rows, reading)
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
            "lavoro",
        }
        # STUDI PROF. names, once, each CCNL with a word that starts that way.
        shorts = {
            short: {
                ccnl
                for ccnl, tokens in names.items()
                if any(token.startswith(short) for token in tokens)
            }
            for short in re.findall(r"\b([a-z]{3,})\.", low)
        }
        for ccnl, tokens in names.items():
            whole = sum(1 / frequency[token] for token in stated & tokens)
            short = sum(1 / len(found) for found in shorts.values() if ccnl in found)
            score = round(whole + short, 9)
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


def match_level_json(raw: str, codes_json: str) -> str:
    """JSON glue of :func:`match_level` for the page.

    Returns:
        The level code as JSON, ``null`` when the CCNL has none.
    """
    return json.dumps(match_level(raw, json.loads(codes_json)))


def read_payslip_json(words_json: str, catalog_json: str) -> str:
    """JSON glue of :func:`read_payslip` for the page.

    Returns:
        The reading as JSON.
    """
    rows = rows_of_words([tuple(word) for word in json.loads(words_json)])
    return json.dumps(read_payslip(rows, json.loads(catalog_json)))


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
