"""Pelli Assopellettieri, definitive text of 22 December 2023 (CNEL 20201).

The rules below used to cite CNEL 20098.pdf, the CCNL of UNILAVORO PMI,
UNIPEL, FILP and CONFSAL. In the Assopellettieri text:

- art. 38 (p. 71): overtime at the actual monthly pay over 173; holiday
  work 45%, night holiday work 55%;
- art. 43 (p. 76): Sunday work with rest on another day takes the holiday
  premium; art. 44 A: the compensatory rest day is a holiday;
- art. 50 (pp. 83-84): travel refunds the documented or agreed expenses,
  with no daily allowance;
- art. 104 (Parte Sellerie, pp. 151-152): a team-work premium of 1.05% only
  for automobile and cycle saddlery; the general part sets none.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.coverage.basis.models import CapabilityBasisKind
from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")

_ID = "pelli-cuoio-industria-assopellettieri"
_SHA = "f81f9d1fb9118271af0d597ec48802c931af6f063e8ae16c89f90fe1cc4ca954"


def _sha(provenance: RuleProvenance) -> str | None:
    location = provenance.location
    return None if location is None else location.source_document.sha256


def test_travel_and_shift_work_carry_no_premium() -> None:
    """No daily travel allowance, no shift premium outside the Sellerie."""
    rules = load_ccnl(_ID).work_rules
    assert rules is not None
    bases = {f: rules.capability_basis[f] for f in ("shift_work", "travel_allowance")}
    assert {f: b.kind for f, b in bases.items()} == dict.fromkeys(
        bases, CapabilityBasisKind.NONE_IN_CCNL
    )
    assert {_sha(b.provenance) for b in bases.values()} == {_SHA}


def test_the_rest_day_premiums_are_those_of_holiday_work() -> None:
    """Sunday and rest day 45%, night on the rest day 55%, from the text."""
    rules = load_ccnl(_ID).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = {
        b.work: b
        for b in rules.time_supplements.supplement_bands
        if b.work in {"sunday", "rest_day", "night_holiday_compensatory_rest"}
    }
    assert {w: b.rate.periods[0].value for w, b in bands.items()} == {
        "sunday": Decimal("0.45"),
        "rest_day": Decimal("0.45"),
        "night_holiday_compensatory_rest": Decimal("0.55"),
    }
    assert {_sha(b.provenance) for b in bands.values()} == {_SHA}
