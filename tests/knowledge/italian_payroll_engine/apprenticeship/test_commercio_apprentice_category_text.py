"""Commercio Confcommercio arts. 69-70, the apprentice tracks beyond art. 65.

- art. 69 (2026 text, PDF pp. 80-82, Tabella B): profiles homologous to the
  artisan ones last up to 48 months for the final II and III levels and 42
  for the IV; by art. 54 the first half is paid two levels below the
  destination and the second one level below;
- art. 70 (PDF p. 82): the first-level apprentice is paid, for the hours at
  the employer beyond the training plan, "primo e secondo anno: 50%; terzo
  anno: 65%; eventuale quarto anno: 70%" of the qualified worker; the hours
  of training at the employer are paid at 10% (D.Lgs. 81/2015 art. 43 c. 7).

Arts. 48-50, 52, 63-64 (numerical proportion, age limits, general rules,
probation, scope, confirmation rate) set who may be hired as an apprentice
and do not change the payslip.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL = load_ccnl("commercio-confcommercio")


@pytest.mark.census("commercio-confcommercio")
def test_the_tabella_b_tracks_of_art_69() -> None:
    """48 months for levels II and III, 42 for level IV, by halves."""
    tracks = {
        t.name: (
            t.destination_levels,
            t.training_months,
            [(p.months_from, p.levels_below) for p in t.periods],
        )
        for t in _CCNL.apprenticeship
        if isinstance(t, ApprenticeshipUnderClassification)
        and t.name.startswith("tabella_b")
    }

    assert tracks == {
        "tabella_b_48_mesi": (("2", "3"), 48, [(0, 2), (24, 1)]),
        "tabella_b_42_mesi": (("4",), 42, [(0, 2), (21, 1)]),
    }


@pytest.mark.census("commercio-confcommercio")
def test_the_first_level_pay_of_art_70() -> None:
    """50% for two years, 65% the third, 70% the fourth; training at 10%."""
    (track,) = [t for t in _CCNL.dual_apprenticeship if t.name == "primo_livello"]

    assert [(p.months_from, p.work_rate) for p in track.periods] == [
        (None, Decimal("0.50")),
        (12, Decimal("0.50")),
        (24, Decimal("0.65")),
        (36, Decimal("0.70")),
    ]
    assert track.company_training_rate == Decimal("0.10")
