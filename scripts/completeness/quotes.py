"""Check the quotes of a documentary survey against the signed texts.

Each institute or exclusion of a survey may give the page of its clause and
a verbatim passage (:class:`~scripts.completeness.survey.Quoted`).  This
script finds every passage again in the text of its page, so the reading of
a signed text can be repeated, also for the clauses the engine does not
read yet.  The texts are the page texts of each edition, one file per page
named ``<sha256>/<page>.txt`` under ``--texts`` (``pdftotext -f N -l N`` of
the PDF, or the OCR of a scanned page); the script reads no network.

    python scripts/completeness/quotes.py commercio-confcommercio --texts DIR
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.completeness.survey import Survey, load_survey

__all__ = ["missing_quotes", "normalised"]

_SPACE = re.compile(r"\s+")
_HYPHEN = re.compile(r"-\s+")


def normalised(text: str) -> str:
    """Return ``text`` with line breaks, hyphenation and spacing evened out.

    Returns:
        The text in lower case, a hyphen at a line end joined, every run of
        white space one space.
    """
    return _SPACE.sub(" ", _HYPHEN.sub("", text)).strip().lower()


def missing_quotes(survey: Survey, texts: Path) -> list[str]:
    """Return the quoted clauses of ``survey`` not found on their page.

    Returns:
        One message per clause whose page text is missing or does not hold
        its quote; clauses without a page or a quote are skipped.
    """
    problems: list[str] = []
    for row in (*survey.institutes, *survey.exclusions):
        if row.page is None or not row.quote.strip():
            continue
        edition = survey.texts[row.text]
        page = texts / edition.sha256 / f"{row.page}.txt"
        name = getattr(row, "id", None) or getattr(row, "institute", "")
        if not page.exists():
            problems.append(f"{name}: no text of page {row.page} of {edition.version}")
        elif normalised(row.quote) not in normalised(page.read_text(encoding="utf-8")):
            problems.append(
                f"{name}: quote not on page {row.page} of {edition.version}"
            )
    return problems


def main(argv: list[str]) -> int:
    """Check the quotes of one survey.

    Returns:
        1 when a quote is not found, else 0.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ccnl_id")
    parser.add_argument("--texts", type=Path, required=True)
    args = parser.parse_args(argv)
    survey = load_survey(args.ccnl_id)
    if survey is None:
        print(f"no survey for {args.ccnl_id}", file=sys.stderr)
        return 1
    problems = missing_quotes(survey, args.texts)
    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"Quotes checked: {len(problems)} not found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
