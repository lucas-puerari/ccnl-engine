"""Direct checks of wage-support ceilings and effective periods."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.support.models import (
    SupportBand,
    SupportLimits,
    WageSupportRules,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_D = Decimal
_PROVENANCE = RuleProvenance(status=ProvenanceStatus.MISSING, note="test")
_LIMITS = SupportLimits(
    valid_from=date(2026, 1, 1),
    valid_until=date(2026, 4, 1),
    bands=(
        SupportBand(maximum=_D(850), below=_D(2100), through=_D(2000)),
        SupportBand(maximum=_D(920), below=_D(2200)),
        SupportBand(maximum=_D(975), through=_D(2300)),
    ),
    default_maximum=_D(1100),
    general_maximum=_D(950),
    provenance=_PROVENANCE,
)


@pytest.mark.parametrize(
    ("wage", "ceiling"),
    [(2000, 850), (2001, 920), (2199, 920), (2200, 975), (2300, 975), (2301, 1100)],
)
def test_first_ceiling_respects_both_types_of_bound(wage: int, ceiling: int) -> None:
    """Through is inclusive, below is not, and overlapping rows retain order."""
    assert _LIMITS.maximum(_D(wage)) == _D(ceiling)


def test_omitted_bounds_are_unlimited() -> None:
    """An open band applies above even the default maximum."""
    assert SupportBand(maximum=_D(800)).covers(_D(999999))


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        (date(2025, 12, 31), None),
        (date(2026, 1, 1), 1100),
        (date(2026, 3, 31), 1100),
        (date(2026, 4, 1), None),
        (date(2026, 5, 1), 1300),
        (date(2026, 6, 1), None),
    ],
)
def test_publication_has_exclusive_ends_and_no_gap_fallback(
    day: date, expected: int | None
) -> None:
    """Use the later row only from its publication date."""
    later = _LIMITS.model_copy(
        update={
            "valid_from": date(2026, 5, 1),
            "valid_until": date(2026, 6, 1),
            "default_maximum": _D(1300),
        }
    )
    rule = WageSupportRules(
        rate=_D(".8"), limits=(_LIMITS, later), provenance=_PROVENANCE
    )
    found = rule.limits_at(day)
    assert (None if found is None else found.default_maximum) == (
        None if expected is None else _D(expected)
    )
