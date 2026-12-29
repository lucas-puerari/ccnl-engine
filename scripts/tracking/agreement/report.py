"""List the agreements the CNEL archive published for the contracts we hold.

The CNEL publishes its current archive of national agreements as open data,
updated every week, under the Italian Open Data License v2.0.  This script
downloads it once and lists the agreements of the last months that carry the
CNEL code of a bundled contract and are signed after the ``agreement_date``
on record, when there is one.  An agreement listed may already be in the
bundle, or change no amount: the list says where to look, it changes no data.

The archive is late: half of the agreements appear over two months after the
signature.  A renewal just signed has to be searched on the sites of the
parties.

Run with::

    python scripts/tracking/agreement/report.py [--days 120] [--today YYYY-MM-DD]

The list goes to standard output, the counts to standard error.  The script
fails when the archive is empty or holds none of our codes, so a changed
format is not taken for a quiet week.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any, Final

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.provenance.rules import KNOWLEDGE_DIR

__all__ = ["Contract", "contracts", "download", "main", "recent", "render"]

#: The page of the open data, with the licence.
PAGE: Final = "https://www.cnel.it/archivio-contratti/contratti-open-data"
LICENCE: Final = "https://www.dati.gov.it/iodl/2.0/"
ARCHIVE: Final = (
    "https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca"
    "/pubblica/open-data?type=ARCHIVIO_CORRENTE"
)
USER_AGENT: Final = "italian-payroll-engine-agreement-check/1.0"
TIMEOUT: Final = 120
#: Longest title printed.
_TITLE: Final = 140

Json = dict[str, Any]


@dataclass(frozen=True)
class Contract:
    """A bundled contract and the date of the agreement it holds."""

    ccnl_id: str
    signed: date | None


def _date(value: object) -> date | None:
    try:
        return date.fromisoformat(value[:10]) if isinstance(value, str) else None
    except ValueError:
        return None


def contracts(root: Path = KNOWLEDGE_DIR) -> dict[str, list[Contract]]:
    """Return the bundled contracts by CNEL code, without those that have none.

    Returns:
        ``{code: contracts}``.
    """
    found: dict[str, list[Contract]] = defaultdict(list)
    for path in sorted((root / "agreement").glob("*.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))["meta"]
        code = meta["cnel_code"]
        if code != "N/A":
            signed = _date(meta.get("agreement_date"))
            found[code].append(Contract(meta["ccnl_id"], signed))
    return dict(found)


def download(url: str = ARCHIVE) -> list[Json]:
    """Download the current archive.

    Returns:
        One record per agreement.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})  # noqa: S310
    with urllib.request.urlopen(request, timeout=TIMEOUT) as answer:  # noqa: S310
        records: list[Json] = json.load(answer)["data"]
    return records


def recent(
    records: list[Json], ours: dict[str, list[Contract]], since: date
) -> list[Json]:
    """Return the agreements of our codes published from ``since``, newest first.

    An agreement stays out when every contract of its code already records
    one signed that day or later.

    Returns:
        The records.

    Raises:
        ValueError: If no record carries a code of ours.
    """
    known = [r for r in records if r.get("codiceCcnl") in ours]
    if not known:
        msg = (
            f"none of our codes in the {len(records)} records: has the format changed?"
        )
        raise ValueError(msg)
    found = []
    for record in known:
        published, signed = (
            _date(record.get(key)) for key in ("dataPubblicazione", "dataStipula")
        )
        if published is None or published < since:
            continue
        held = [contract.signed for contract in ours[record["codiceCcnl"]]]
        if signed and all(day is not None and day >= signed for day in held):
            continue
        found.append(record)
    return sorted(
        found,
        key=lambda r: (r["dataPubblicazione"], str(r.get("idAccordo"))),
        reverse=True,
    )


def _code(text: object) -> str:
    """Quote outside text as inline code: no link, mention or markup works.

    Returns:
        Markdown.
    """
    flat = re.sub(r"[\s`]+", " ", str(text or "")).strip()
    return f"`{flat[:_TITLE]}`" if flat else "`-`"


def render(found: list[Json], ours: dict[str, list[Contract]]) -> str:
    """Render the agreements as a list to tick, or nothing when there are none.

    Returns:
        Markdown.
    """
    if not found:
        return ""
    lines = [
        "Agreements the CNEL archive published for our contracts. Tick one when",
        "it is in the bundle or changes nothing: it stays ticked.",
        "",
    ]
    for record in found:
        ids = ", ".join(f"`{c.ccnl_id}`" for c in ours[record["codiceCcnl"]])
        lines.append(
            f"- [ ] {ids}: {_code(record.get('tipologiaAccordo'))} "
            f"signed {_code(record.get('dataStipula'))}, "
            f"published {_code(record.get('dataPubblicazione'))}, "
            f"{_code(record.get('titolo'))} "
            f"(CNEL {_code(record['codiceCcnl'])}, "
            f"agreement {_code(record.get('idAccordo'))})"
        )
    lines += ["", f"Source: [CNEL open data]({PAGE}), licence [IODL 2.0]({LICENCE})."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Print the agreements to look at.

    Returns:
        0; an archive out of reach or changed raises.
    """
    parser = argparse.ArgumentParser(description="List the new CNEL agreements.")
    parser.add_argument("--days", type=int, default=120)
    parser.add_argument("--today", type=date.fromisoformat)
    args = parser.parse_args(argv)
    today = args.today or datetime.now(tz=UTC).date()
    ours = contracts()
    records = download()
    found = recent(records, ours, today - timedelta(days=args.days))
    absent = sorted(set(ours) - {r.get("codiceCcnl") for r in records})
    print(
        f"{len(records)} agreements in the archive, {len(found)} to look at; "
        f"{len(ours) - len(absent)} of our {len(ours)} codes found"
        + (f", not {', '.join(absent)}" if absent else ""),
        file=sys.stderr,
    )
    print(render(found, ours), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
