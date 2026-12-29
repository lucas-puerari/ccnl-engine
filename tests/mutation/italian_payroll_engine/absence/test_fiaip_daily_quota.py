"""The daily quota of the agenti immobiliari FIAIP CCNL of 19 May 2025.

Art. 160 (p. 96, sha256
560d16410d3e41dc0bfb00bfe2a40ef65f2cd900234aeaee92018ed9fa21ead5): "La
quota giornaliera della retribuzione si ottiene, in tutti i casi,
dividendo l'importo mensile per il divisore convenzionale 26 [...] sia per
le trattenute che per il pagamento delle giornate lavorative".
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms


@pytest.mark.census("agenti-immobiliari-fiaip")
def test_an_unpaid_day_deducts_one_twenty_sixth() -> None:
    """Level IV from 1 January 2026, EUR 1,782.68 (art. 163).

    One unpaid day: 1782.68 / 26 = 68.5646... = 68.56.
    """
    terms = HourlyTerms(
        ccnl=load_ccnl("agenti-immobiliari-fiaip"),
        chain=MonthlyPayChain(
            base=Decimal("1782.68"), seniority=Decimal(0), allowances=()
        ),
    )

    quota = resolve_absence(
        AbsenceEvent(date(2026, 3, 18), Decimal(8), working_days=1), terms
    )

    assert quota.amount == Decimal("68.56")
    assert quota.method is DailyDivisorMethod.BY_26
