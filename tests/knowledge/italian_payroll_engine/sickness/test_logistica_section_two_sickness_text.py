"""Logistica, section two (ex magazzini generali), art. 77 cc. 7-8 (pp. 95-96).

"Il lavoratore non in prova, ha diritto all'intera retribuzione di fatto
netta [...] per i primi 6 mesi e metà di essa per i successivi 6 mesi."
"Il trattamento economico sopra stabilito cesserà qualora [...] durante 30
mesi consecutivi i 12 mesi"; the job is kept 15 months within 30.

Several sicknesses count months of 30 days: days 1-180 at the whole net pay,
181-360 at half, then none while the job is kept to day 450.  One alone counts
months of the calendar: from 2 March 2026 six are 184 days, fifteen 457.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("logistica-trasporto-confetra")

_NEW = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 11))


def _first_day(earlier_days: int) -> tuple[Decimal, bool]:
    rules = load_ccnl("logistica-trasporto-confetra").work_rules
    assert rules is not None
    sick = rules.legacy_section_sickness_rules
    assert sick is not None
    assert sick.cumulation is not None
    assert (sick.net_basis, sick.full_pay_integration_rate) == (True, Decimal(1))
    earlier = (
        ()
        if not earlier_days
        else (
            SicknessEpisode(
                "earlier",
                date(2025, 1, 1),
                date(2025, 1, 1) + timedelta(days=earlier_days - 1),
            ),
        )
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(30, _NEW.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, _NEW, earlier, worker)
    limits = (180, 450) if earlier_days else (184, 457)
    assert (treatment.band.full_pay_days, treatment.band.comporto_days) == limits
    day = treatment.day(1, _NEW.started_on)
    return day.rate, day.beyond_comporto


@pytest.mark.parametrize(
    ("earlier", "rate"),
    [(0, Decimal(1)), (180, Decimal("0.5")), (360, Decimal(0))],
    ids=["first-six-months", "next-six-months-half", "after-twelve-months"],
)
def test_six_months_whole_six_at_half_then_none(earlier: int, rate: Decimal) -> None:
    """The net pay in full, then half, then none, the job still kept."""
    assert _first_day(earlier) == (rate, False)
