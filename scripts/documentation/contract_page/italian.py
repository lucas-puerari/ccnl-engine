"""Italian amounts, dates and states shared by the contract pages."""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Final

_MONTHS: Final = (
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

#: Who verified a CCNL, by readiness: every use has "Verifica" beside or above it.
READINESS: Final[dict[str, str]] = {
    "draft": "📝 Bozza",
    "ai_verified": "🤖 AI",
    "human_verified": "🧑 Persona",
}


def number(value: Decimal | int, decimals: int = 0) -> str:
    """Return a number with the Italian separators.

    Returns:
        ``1.292,46`` for a value with two decimals.
    """
    return f"{value:,.{decimals}f}".translate(str.maketrans(",.", ".,"))


def euro(amount: str | None) -> str:
    """Return an amount in euros.

    Returns:
        ``1.292,46 €``; ``-`` when the data hold no amount.
    """
    if amount is None:
        return "-"
    try:
        return f"{number(Decimal(amount), 2)} €"
    except InvalidOperation:
        return amount


def day(iso: str | None) -> str:
    """Return a date in words.

    Returns:
        ``1° novembre 2026``; ``-`` when the data hold no date.
    """
    if not iso:
        return "-"
    value = date.fromisoformat(iso)
    first = "1°" if value.day == 1 else str(value.day)
    return f"{first} {_MONTHS[value.month - 1]} {value.year}"


def month(iso: str | None) -> str:
    """Return the month of a date on one line, for narrow columns.

    Returns:
        ``marzo 2024``; ``-`` when the data hold no date.
    """
    if not iso:
        return "-"
    value = date.fromisoformat(iso)
    return f"{_MONTHS[value.month - 1]}&nbsp;{value.year}"


def collapsed(title: str, lines: list[str], kind: str = "note") -> list[str]:
    """Return lines inside a closed block that the reader opens by its title.

    Returns:
        The block, its content indented, then a blank line.
    """
    body = [f"    {line}".rstrip() for line in lines]
    while body and not body[-1]:
        body.pop()
    return [f'??? {kind} "{title}"', *body, ""]


def cell(text: str) -> str:
    """Return a text that fits in one cell of a Markdown table.

    Returns:
        The text on one line, with its pipes escaped.
    """
    return " ".join(text.split()).replace("|", "\\|")


_ENGLISH_MONTHS: Final = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_ENGLISH_DATE: Final = re.compile(
    rf"(?:\b(of|from|to) )?\b(\d{{1,2}}) ({'|'.join(_ENGLISH_MONTHS)}) (\d{{4}})\b"
)
_JOIN: Final = {"of": "del ", "from": "dal ", "to": "al ", None: ""}
#: Words the maintainers of the data write around an article.
_WORDS: Final = (
    (r"\bsigned PDF\b", "PDF"),
    (r"\bApprenticeship Allegato\b", "Allegato apprendistato"),
    (r"\b[Pp]reviously\b", "prima"),
    (r"\b(?:the )?renewal\b", "rinnovo"),
    (r"\bRenewal\b", "Rinnovo"),
    (r"\b[Aa]nnexed\b", "allegato"),
    (r"\b[Aa]nnex(?:es)?\b", "Allegato"),
    (r"\baccord\b", "accordo"),
    (r"\bTable\b", "Tabella"),
    (r"\btable\b", "tabella"),
    (r"\btables\b", "tabelle"),
    (r"\brow\b", "riga"),
    (r"\brows\b", "righe"),
    (r"\bpoint\b", "punto"),
    (r"\bpoints\b", "punti"),
    (r"\barts\b", "artt"),
    (r"\bArts\b", "Artt"),
    (r"\b[Pp]age(?= \d)", "p."),
    (r"\b[Pp]ages(?= \d)", "pp."),
    (r"\bSugar\b", "Zucchero"),
    (r"\b[Aa]rticle\b", "Articolo"),
    (r"\b[Aa]ppendix\b", "Appendice"),
    (r"\bSection\b", "Sezione"),
    (r"\bProtocol\b", "Protocollo"),
    (r"\bnote\b", "nota"),
    (r"\brule\b", "norma"),
    (r"\band\b", "e"),
)
_ENGLISH_WORDS: Final = (  # noqa: SIM905 - a literal is a word per line
    "abrogation absence accommodation accords? accrual accrued added "
    "adhesion advanced after agency agreement air allocation allowances? "
    "alternative amended amendment amounts? annual applicative apprentices? "
    "apprenticeship arduous arrears articles? assembly assessment assistant "
    "association authorizes auxiliary awards? bank begins benefits? bilateral "
    "boards? breaks? caissons casings check classification clauses? collective "
    "common company compressed concessions congress construction "
    "contributions? conventional corporate cross days? death declaration "
    "deductions? differences discomfort discontinuous discrimination divisor "
    "dues during economic education elastic election employees? employers? "
    "entity establishments exams? examination exceptional exclusion express "
    "extraordinary fees? finance first fixed flexibility for forfeiture "
    "former fourteenth free from fund gender general grade guarantee guaranteed "
    "higher hired historical holidays? hourly hours illustration "
    "increases? increments? induction industrial industry initial initiatives "
    "injury insertion integrated internal invalidity items? its joining june "
    "last leave levels? lines? lodging lower march maternal maternity maximum "
    "may meals? minimum minutes? mixed months? monthly motorway move mutualized "
    "national natural new newly night notes notices? notification off office "
    "one opening optional ordinary outside overnight overtime pages? paragraph "
    "parental parenting pay payments? pension performance periods? permanent "
    "personal phased physical pieceworker place points? premium presence printed "
    "probation procedure professional profiles? proportional protocol public "
    "qualification qualified qualifying railway rain rates? rebate recognition "
    "reduction reference regional regulation reimbursement reinsertion remote "
    "renewed replaced replacement replaces resignation restored "
    "rows? safety salary sales same saturday schedule school scope second "
    "section sector security seniority sentence september settlement share sheet "
    "shift sick sickness signed sites small smaller snow special split statute "
    "student substitute supersedes supplemental supplementary "
    "suspension temporary territorial text the third thirteenth through title "
    "training transitional? transitory travel undertaking underwater unified "
    "union unpaid variations victims violence visit voluntary wages? weather "
    "withheld without work workers? workplace and of with by on under over not "
    "only years"
).split()
_ENGLISH: Final = re.compile(rf"\b(?:{'|'.join(_ENGLISH_WORDS)})\b", re.IGNORECASE)
#: One more number of a list or range, never a share such as ``8%``.
_MORE: Final = r"(?:(?:, | e |-)\d+(?:\([\w-]+\))*(?![%.\w]))*"
_CITATION: Final = re.compile(
    r"\b(?:(?:[Aa]rtt?\.?|[Aa]rticol[oi]) ?\d+[\w-]*"
    r"(?: (?:bis|ter|quater)\b)?(?:\([\w-]+\))*"
    + _MORE
    + r"|All\. ?\d+|[Aa]llegato (?:apprendistato(?: art\. \d+)?|[A-Z0-9]+\b(?: §\d+)?))"
)
_PAGE: Final = re.compile(r"(?:PDF )?\bpp?\. ?\d+" + _MORE)
#: The edition a text starts from and its section and title, kept when reduced.
_LEAD: Final = re.compile(
    r"^(?:\d{4}(?:-\d{4})? )?(?:Sez\. [IVXL]+(?: Tit\. [IVXL]+)? )?"
)
#: Where a text turns to what came before, and a text it no longer applies.
_EARLIER: Final = re.compile(r";|\bprima (?=(?:\d{4} )?[Aa]rt)")
_REPLACED: Final = re.compile(
    r"\b(?:replacement|replacing|abrogation|replaces|supersedes) (?:of )?(?:the )?"
    r"(?:\d{4} )?[Aa](?:rtt?\.?|rticolo) ?\d+[\w()-]*"
)


def article(section: str) -> str:
    """Return the article of a source in Italian.

    The data name it in the words of their maintainers, partly English.  A
    text that stays partly English leaves its first article and page.

    Returns:
        ``Art. 50 (rinnovo del 28 maggio 2026, p. 29)``.
    """

    def _date(match: re.Match[str]) -> str:
        join, number_, name, year = match.groups()
        first = "1°" if number_ == "1" else number_
        joined = _JOIN[join]
        if first.startswith(("8", "11")) and joined:
            joined = f"{joined[:-2]}ll'" if joined != "al " else "all'"
        return f"{joined}{first} {_MONTHS[_ENGLISH_MONTHS.index(name)]} {year}"

    text = _ENGLISH_DATE.sub(_date, cell(section))
    for pattern, word in _WORDS:
        text = re.sub(pattern, word, text)
    return _reference_only(text) if _ENGLISH.search(text) else text


def _reference_only(text: str) -> str:
    """Return the article and pages a text cites as in force.

    What follows the first semicolon or ``prima``, and an article named as
    replaced, are left out.  Only the first article counts, with the one it
    annexes: a later one may belong to a law or to an older text.

    Returns:
        ``2019 Art. 65, PDF p. 3``; ``nel testo`` when it cites neither.
    """
    current = _REPLACED.sub("", _EARLIER.split(text, maxsplit=1)[0])
    found_articles = [found.group() for found in _CITATION.finditer(current)]
    kept = 2 if found_articles[:1] and found_articles[0].startswith("All") else 1
    articles = dict.fromkeys(found_articles[:kept])
    pages = dict.fromkeys(found.group() for found in _PAGE.finditer(current))
    parts = [*articles, *pages]
    if not parts:
        return "nel testo"
    lead = _LEAD.match(text)
    return f"{lead.group() if lead else ''}{', '.join(parts)}"
