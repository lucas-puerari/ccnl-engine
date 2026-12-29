"""List the ``awaiting-source`` issues whose expected date has passed.

An issue labelled ``awaiting-source`` waits for a document nobody published
yet.  Its text may say when it is expected, on a line with ``Expected:`` or
``Next check:`` and a date in English: ``31 January 2027``, or ``January
2027``, which counts as the last day of the month.  The first date of the
line is the one that counts.

Run with::

    gh issue list --label awaiting-source --limit 200 --json number,body > open.json
    python scripts/tracking/awaiting/report.py open.json [--today YYYY-MM-DD]

The list goes to standard output; the issues without a date, which nobody
is reminded of, go to standard error.  Standard library only.
"""

from __future__ import annotations

import argparse
import calendar
import json
import re
import sys
from datetime import UTC, date, datetime
from operator import itemgetter
from pathlib import Path
from typing import Any, Final

__all__ = ["due", "expected", "main", "render"]

_MONTHS: Final = {name: n for n, name in enumerate(calendar.month_name) if name}
_LINE: Final = re.compile(
    r"^\W*(?:Expected|Next check)\W*:(.*)$", re.IGNORECASE | re.MULTILINE
)
_DATE: Final = re.compile(rf"(?:(\d{{1,2}}) )?({'|'.join(_MONTHS)}) (\d{{4}})")


def expected(body: str) -> date | None:
    """Return the first date of the ``Expected`` or ``Next check`` line.

    Returns:
        The date, or ``None`` when the text gives none that exists.
    """
    for line in _LINE.findall(body):
        for day, month, year in _DATE.findall(line):
            number = _MONTHS[month]
            last = calendar.monthrange(int(year), number)[1]
            if day and not 1 <= int(day) <= last:
                continue
            return date(int(year), number, int(day) if day else last)
    return None


def due(issues: list[dict[str, Any]], today: date) -> list[tuple[int, date]]:
    """Return the issues expected before ``today``, oldest date first.

    Returns:
        ``(number, expected date)`` pairs.
    """
    dated = ((i["number"], expected(i["body"] or "")) for i in issues)
    late = [(number, day) for number, day in dated if day is not None and day < today]
    return sorted(late, key=itemgetter(1, 0))


def render(late: list[tuple[int, date]]) -> str:
    """Render the list, or nothing when no date has passed.

    Returns:
        Markdown.
    """
    if not late:
        return ""
    rows = "\n".join(f"- #{number}: expected by {day}" for number, day in late)
    return (
        "The date these issues wait for has passed. Look for the source, then "
        f"close the issue or write a new date in it.\n\n{rows}\n"
    )


def main(argv: list[str] | None = None) -> int:
    """Print the issues to look at.

    Returns:
        Always 0.
    """
    parser = argparse.ArgumentParser(description="List the late awaiting issues.")
    parser.add_argument("issues", type=Path)
    parser.add_argument("--today", type=date.fromisoformat)
    args = parser.parse_args(argv)
    issues = json.loads(args.issues.read_text(encoding="utf-8"))
    today = args.today or datetime.now(tz=UTC).date()
    undated = [f"#{i['number']}" for i in issues if expected(i["body"] or "") is None]
    late = due(issues, today)
    print(
        f"{len(issues)} open, {len(late)} past the date, "
        f"{len(undated)} without a date: {', '.join(sorted(undated)) or 'none'}",
        file=sys.stderr,
    )
    print(render(late), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
