"""Alimentari art. 47, PDF pp. 109-110.

"Fino a 5 anni compiuti": "Per i primi 186 giorni di calendario" the whole
pay, then nothing; "Oltre 5 anni": the whole pay for 186 days and "Per i
successivi 179 giorni di calendario" half of it.  The company "integrerà
l'indennità corrisposta dallo stesso in modo da raggiungere il 100 o il 50
per cento della retribuzione normale netta".  With an earlier episode of 186
days, a new ten-day episode pays half to a worker of six years, and lies
beyond the 186 days of conservation of a worker of four years.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_NEW = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 11))
_EARLIER = SicknessEpisode("earlier", date(2025, 7, 1), date(2026, 1, 2))


def _treatment(
    months: int, earlier: tuple[SicknessEpisode, ...]
) -> CumulativeTreatment:
    rules = load_ccnl("alimentari-federalimentare").work_rules
    assert rules is not None
    sick = rules.sickness_rules
    assert sick is not None
    assert sick.cumulation is not None
    assert (sick.net_basis, sick.full_pay_integration_rate) == (True, Decimal(1))
    assert sick.cumulation.reduced_integration_rate == Decimal("0.50")
    worker = SicknessWorker(
        seniority=SeniorityFact(months, _NEW.started_on, SenioritySource.PAYSLIP)
    )
    return CumulativeTreatment(sick, sick.cumulation, _NEW, earlier, worker)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("months", "band", "rate"),
    [(48, (186, 186), Decimal(1)), (72, (186, 365), Decimal(1))],
    ids=["up-to-five-years", "over-five-years"],
)
def test_a_first_episode_is_paid_in_full(
    months: int, band: tuple[int, int], rate: Decimal
) -> None:
    """186 days of whole pay; the conservation 186 or 365 days."""
    treatment = _treatment(months, ())

    assert (treatment.band.full_pay_days, treatment.band.comporto_days) == band
    assert treatment.day(1, _NEW.started_on).rate == rate


@pytest.mark.census("alimentari-federalimentare")
def test_after_186_days_a_senior_worker_gets_half() -> None:
    """Over five years: the 179 days after the first 186 at 50%."""
    assert (_EARLIER.ended_on - _EARLIER.started_on).days + 1 == 186
    treatment = _treatment(72, (_EARLIER,))

    days = [treatment.day(i, date(2026, 3, 1 + i)) for i in range(1, 11)]

    assert {(day.rate, day.beyond_comporto) for day in days} == {
        (Decimal("0.50"), False)
    }


@pytest.mark.census("alimentari-federalimentare")
def test_after_186_days_a_junior_worker_gets_nothing() -> None:
    """Up to five years: past the 186 days of conservation, the day is unpaid."""
    treatment = _treatment(48, (_EARLIER,))

    assert treatment.day(1, _NEW.started_on).beyond_comporto
