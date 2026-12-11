"""The two FIPE configurations keep their shared institutes identical.

The CCNL Pubblici esercizi FIPE and its ristorazione collettiva variant
apply the same clauses for absences, sickness, Sunday holidays and the
hourly parental leave: the four blocks are identical, sources included.
A change to one variant only is a drift, unless the clause itself differs
for the variant: then the block leaves this list with the reason.  The
other institutes (leave, notice, time supplements, ...) differ by design.
"""

from __future__ import annotations

import json
from importlib.resources import files

import pytest

_GENERAL = "pubblici-esercizi-fipe-angem"
_COLLECTIVE = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
#: Blocks of ``work_rules`` both variants share.
_SHARED = ("absence_rules", "sickness_rules", "sunday_holidays", "parental_hourly")


def _work_rules(slug: str) -> dict[str, object]:
    data = json.loads(
        files("ccnl_engine").joinpath(f"knowledge/agreement/{slug}.json").read_text()
    )
    rules: dict[str, object] = data["work_rules"]
    return rules


@pytest.mark.parametrize("block", _SHARED)
def test_the_shared_blocks_are_identical(block: str) -> None:
    """A block changed in one variant only fails here."""
    general, collective = _work_rules(_GENERAL), _work_rules(_COLLECTIVE)

    assert block in general
    assert general[block] == collective[block]
