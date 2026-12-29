"""Order of the CCNLs on the pages: by the workers they cover, largest first.

``meta.workers_estimate`` holds the number the CNEL prints for the CNEL code
of the file, or an estimate marked ``~`` where the CNEL prints none.  Files
that share a code share its number: it is the total of them all.
"""

from __future__ import annotations

import json
import re
from functools import cache

from scripts.provenance.rules import KNOWLEDGE_DIR

__all__ = ["by_workers", "workers", "workers_text"]

_WORKERS = re.compile(r"(\d+(?:[.,]\d+)?)([kKmM]?)")


def workers(text: object) -> int:
    """Return the number of workers of a count or of an estimate as ``~120k``.

    Returns:
        The number as an integer, 0 when it cannot be read.
    """
    match = _WORKERS.search(str(text or "").replace(" ", ""))
    if match is None:
        return 0
    value = float(match.group(1).replace(",", "."))
    unit = {"k": 1_000, "m": 1_000_000}.get(match.group(2).lower(), 1)
    return int(value * unit)


def workers_text(text: object) -> str:
    """Return the number as the pages print it.

    Returns:
        ``1.584.560`` for a count, ``circa 600.000`` for an estimate, ``-``
        when the file states none.
    """
    value = workers(text)
    if not value:
        return "-"
    return f"{'circa ' if '~' in str(text) else ''}{value:,}".replace(",", ".")


@cache
def _covered() -> dict[str, int]:
    return {
        path.stem: workers(
            json.loads(path.read_text(encoding="utf-8"))["meta"].get("workers_estimate")
        )
        for path in (KNOWLEDGE_DIR / "agreement").glob("*.json")
    }


def by_workers(slug: str) -> tuple[int, str]:
    """Return the sort key of a CCNL: most workers first, then its id.

    Returns:
        The key; a CCNL that is not bundled goes last.
    """
    return (-_covered().get(slug, 0), slug)
