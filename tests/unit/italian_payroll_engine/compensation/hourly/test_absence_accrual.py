"""The Cassa Edile and the riposi annui on the sick and injury days.

The edilizia artigianato CCNL (Art. 21, Art. 27, Art. 28, Allegato B) and
the cooperative CCNL (Art. 58, Art. 66, Art. 67, Allegato C) keep the 18.5%
of ferie and gratifica natalizia during sickness and injury within the
comporto, on the normal hours of the site (40 over 5 days, 8 a day): 18.5%
gross and 14.2% net in sickness, on the injury day and the three INAIL
carenza days after it, 7.4% and 5.7% on days 4-90.  The 4.95% riposi annui
is paid on the carenza days of an illness of at most 6 days and around the
injury day.

March 2026, level 3 operaio, 120 hours worked.  CNA: (1,426.72 + 517.85) /
173 = 11.240289 an hour.  ANCPL: (1,445.31 + 519.54) / 173 = 11.357514.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    WorkerCategory,
)

pytestmark = pytest.mark.legal_scenario
_ANCPL = "edilizia-cooperative-ancpl"


@pytest.mark.parametrize(
    ("months", "comporto", "window"),
    [(12, 274, 15), (48, 365, 18), (80, 456, 24)],
    ids=["two_years", "six_years", "above_six"],
)
def test_ancpl_impiegato_comporto_of_art_99(
    months: int, comporto: int, window: int
) -> None:
    """9 months in 15, 12 in 18, 15 in 24."""
    rules = load_ccnl(_ANCPL).work_rules
    assert rules is not None
    cumulation = rules.sickness_rules_by_category[WorkerCategory.IMPIEGATO].cumulation
    assert cumulation is not None
    band = cumulation.band_of(months)

    assert (band.comporto_days, band.window_months) == (comporto, window)


@pytest.mark.parametrize(
    ("months", "comporto", "window"),
    [(41, 274, 20), (42, 365, 24)],
    ids=["nine_months", "twelve_months"],
)
def test_ancpl_operaio_comporto_of_2004(
    months: int, comporto: int, window: int
) -> None:
    """9 months in 20; 12 in 24 above three years and six months."""
    rules = load_ccnl(_ANCPL).work_rules
    assert rules is not None
    operaio = rules.sickness_rules_by_category[WorkerCategory.OPERAIO]
    (found,) = [
        w
        for w in reversed(operaio.comporto_windows)
        if w.seniority_months_from <= months
    ][:1]

    assert (found.comporto_days, found.window_months) == (comporto, window)
