"""University thirteenth on reduced pay, separate from exit eligibility."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("universita-aran")


def test_reduced_university_thirteenth_amount() -> None:
    """2008 art. 93(1)(g), p. 65; retained D.Lgs.C.P.S. 263/1946 art. 7(3).

    At half pay for one monthly rateo, €1,949.99 / 12 * 0.5 = €81.25 lost.
    """
    full, half = [
        run(
            "thirteenth",
            12,
            ccnl="universita-aran",
            employment={"level_code": "COLLABORATORE"},
            facts={"thirteenth_reduced_ratei": Decimal(amount)},
        )
        for amount in ("0", "0.5")
    ]
    assert full.period_gross - half.period_gross == Decimal("81.25")


def test_sickness_and_criminal_allowance_ratei_use_the_paid_share() -> None:
    """2008 art. 35(8), p. 28; retained art. 7(3) scales the monthly rateo.

    90% of €1,949.99 / 12 = €146.25; 50% = €81.25. For the
    suspension allowance, proportionate rather than zero is a declared reading.
    """
    agreement = load_ccnl("universita-aran")
    day = date(2026, 3, 5)
    sickness = SicknessEpisode("sick", date(2025, 6, 4), day)
    criminal = AbsenceEvent(
        date(2026, 4, 1),
        hours=Decimal(6),
        reason="criminal_case_suspension",
        suspends_accrual=False,
    )
    shares = reduced_shares(agreement, (sickness, criminal))
    assert shares[day] == Decimal("0.9")
    assert shares[date(2026, 4, 1)] == Decimal("0.5")
