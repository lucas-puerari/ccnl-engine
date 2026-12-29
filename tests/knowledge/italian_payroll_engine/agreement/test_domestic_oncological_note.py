"""The oncological comporto note of the domestic CCNL says what the bands do.

Art. 27 c. 6: the comporto is 50% longer for an oncological illness.  The
note of each of the three domestic configurations must name the serious
comporto days its bands apply, and no longer claim the ordinary one.
"""

from __future__ import annotations

import json
import re
from importlib.resources import files

import pytest

_SLUGS = (
    "lavoro-domestico-convivente",
    "lavoro-domestico-convivente-orario-ridotto",
    "lavoro-domestico-non-convivente",
)


def _serious_days(node: object) -> set[int]:
    if isinstance(node, dict):
        found = (
            {node["serious_comporto_days"]}
            if "serious_comporto_days" in node
            else set()
        )
        return found.union(*(_serious_days(v) for v in node.values()))
    if isinstance(node, list):
        return set().union(*(_serious_days(v) for v in node))
    return set()


@pytest.mark.parametrize("slug", _SLUGS)
def test_the_note_names_the_applied_serious_comporto(slug: str) -> None:
    """15, 68 and 270 days in the bands and in the note text."""
    data = json.loads(
        files("italian_payroll_engine")
        .joinpath(f"knowledge/agreement/{slug}.json")
        .read_text()
    )
    (note,) = [
        n
        for n in data["coverage"]["notes"]
        if (n.get("limitation") or {}).get("variant") == "oncological_comporto"
    ]
    days = _serious_days(data["work_rules"])
    stated = {int(d) for d in re.findall(r"\d+", note["text"].split("History:")[0])}
    assert days == {15, 68, 270}
    assert days <= stated
    assert "keeps the ordinary comporto" not in note["text"]
