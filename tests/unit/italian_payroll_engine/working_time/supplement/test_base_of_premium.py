"""A supplement whose base is that of the maggiorazione alone.

Pulizia artigianato art. 20: the hours of a holiday at the "retribuzione globale
oraria", the maggiorazione "calcolata sulla retribuzione tabellare".  Level 5 in
March 2026 with a superminimo of 100.00: (1,444.26 + 100) / 173 = 8.926358 and
1,304.97 / 173 = 7.543179.
"""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_a_base_of_the_whole_supplement_is_the_default() -> None:
    """Commercio names no such clause for any of its bands."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.time_supplements is not None

    bands = work.time_supplements.supplement_bands
    assert bands
    assert not any(band.base_of_premium for band in bands)
