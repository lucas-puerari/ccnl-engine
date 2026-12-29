"""The two FIPE configurations keep their shared institutes identical.

The CCNL Pubblici esercizi FIPE and its ristorazione collettiva variant
apply the same clauses of the general part: the blocks below are identical,
sources included, but for the extraction (who read them, when and in which
review), which each file has of its own.  A change to one variant only is a
drift, unless the clause itself differs for the variant: then the block leaves
this list with the reason.  The other institutes (the permits, the supplement
bands, the hourly pay of the extra staff) differ by design.
"""

from __future__ import annotations

import json
from importlib.resources import files
from typing import Any

import pytest

_GENERAL = "pubblici-esercizi-fipe-angem"
_COLLECTIVE = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
#: Blocks of ``work_rules`` both variants share, by path.
_SHARED = (
    "absence_rules",
    "sickness_rules",
    "sunday_holidays",
    "parental_hourly",
    "fine_caps",
    "absence_fine_cap",
    "leave_rules.permit_deadline",
    "insured_absence.gender_violence",
    "insured_absence.injury",
    "insured_absence.maternity",
    "insured_absence.parental_none",
    "insured_absence.seasonal_advanced",
    "notice.early_end_indemnity",
    "notice.start_deferred_on_dismissal",
    "notice.apprentice_end_days",
    "notice.bands",
    "board_prices",
    "paid_training",
    "union_dues",
    "time_supplements.elastic_allowance",
    "time_supplements.overtime_bank_provenance",
    "time_supplements.rest_extension_26ths",
)


def _without_extraction(value: Any) -> Any:  # noqa: ANN401 - any JSON value
    """Return ``value`` without who read it, when and in which review.

    Returns:
        The same JSON value, ``extraction`` left out at every depth.
    """
    if isinstance(value, dict):
        return {
            k: _without_extraction(v) for k, v in value.items() if k != "extraction"
        }
    return [_without_extraction(v) for v in value] if isinstance(value, list) else value


def _block(slug: str, path: str) -> Any:  # noqa: ANN401 - any JSON value
    """Return the block of ``work_rules`` at ``path``, its extractions left out.

    Returns:
        The JSON value; a missing block raises.
    """
    text = files("italian_payroll_engine").joinpath(f"knowledge/agreement/{slug}.json")
    value: Any = json.loads(text.read_text(encoding="utf-8"))["work_rules"]
    for key in path.split("."):
        value = value[key]
    return _without_extraction(value)


@pytest.mark.parametrize("block", _SHARED)
def test_the_shared_blocks_are_identical(block: str) -> None:
    """A block changed in one variant only fails here."""
    assert _block(_GENERAL, block) == _block(_COLLECTIVE, block)
