"""Marittimi, personale di terra: the notice in the TFR (section 15, PDF p. 27).

Page image: art. 32 c. 7 counts the notice, "anche se sostituito dalla
corrispondente indennità", in the service "agli effetti del trattamento di
fine rapporto"; art. 33 c. 2 lists the pay useful for the TFR, the same items
the indemnity is made of by art. 32 c. 5.  The worker-favourable reading of
the two puts the indemnity in the base.

Art. 14 c. 6 (p. 14) keeps the EAR out of "ogni altro istituto [...] che [...]
implichi la retribuzione come base di calcolo, con l'eccezione del solo TFR":
it is out of the indemnity, of the leave left and of the daily quota.

By hand, level IV hired on 1 June 2025, act of 10 March 2026: 1940.49 x 14 /
12 = 2263.905 a month without the EAR of 42.30, 1 month and a half from the
16th, 3395.86; / 13.5 = 251.55 less 0.50%, 16.98: 234.56 between two
rounded quotas.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)


def test_the_indemnity_is_in_the_tfr_base() -> None:
    """Against the same worker dismissed for just cause."""
    leaver = Leaver("marittimi-industria-armatoriale", "IV", date(2025, 6, 1))
    paid = terminate(leaver, date(2026, 3, 10))
    just = terminate(leaver, date(2026, 3, 10), just_cause=True)

    assert decision(paid, "notice_indemnity_due").amount == Decimal("3395.86")
    assert tfr_quota(paid) - tfr_quota(just) == Decimal("234.56")


def test_the_ear_is_in_the_tfr_and_in_no_other_base() -> None:
    """Every level carries it with the three marks of art. 14 c. 6."""
    ccnl = load_ccnl("marittimi-industria-armatoriale")
    ear = [
        a for level in ccnl.levels for a in level.fixed_allowances if a.code == "EAR"
    ]

    assert len(ear) == len(ccnl.levels) == 8
    assert {
        (a.tfr_relevant, a.indemnity_relevant, a.absence_relevant) for a in ear
    } == {(True, False, False)}
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    assert "EAR" in ccnl.work_rules.time_supplements.hourly_base_excluded
