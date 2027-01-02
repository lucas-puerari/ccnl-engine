"""Distribuzione cooperativa artt. 163 and 164 c. 6 (CNEL 92765, pp. 91-92).

The treatment of an illness goes to a worker with tuberculosis "nel limite massimo
di 180 giorni, dopo di che avrà diritto solo ad una indennità integrativa di euro
15,49 mensili per tutto il periodo in cui si mantiene il diritto [...] alla
conservazione del posto": "fino a diciotto mesi dalla data di sospensione del
lavoro", or "in caso di ricovero, fino a sei mesi dopo la data di dimissione".

Ill from 1 January 2026: day 180 is 29 June 2026, the eighteen months end on 30
June 2027.  DECLARED READING: a part of a month counts by its calendar days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import (
    amount,
    items,
    run,
)

#: Hired on 1 January 2020: the service covers the illness of both years.
_SERVICE = {"seniority": None}

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")


def _ill(
    kind: SeriousIllnessKind | None = SeriousIllnessKind.TUBERCULOSIS_CARE,
    discharged: date | None = None,
) -> SicknessEpisode:
    stays = None if discharged is None else ((date(2026, 2, 1), discharged),)
    return SicknessEpisode(
        "a",
        date(2026, 1, 1),
        date(2027, 12, 31),
        serious_illness_kind=kind,
        hospital_stays=stays,
    )


@pytest.mark.parametrize(
    ("year", "month", "pay"),
    [(2026, 6, "0.52"), (2026, 7, "15.49"), (2027, 6, "15.49")],
    ids=["day-181-alone", "first-whole-month", "month-eighteen"],
)
def test_the_sum_of_a_month_after_the_180_days(year: int, month: int, pay: str) -> None:
    """30 June 2026 alone is 15.49 / 30 = 0.52; then 15.49 a month."""
    result = run(month, _ill(), year=year, employment=_SERVICE)

    assert amount(result, "_daily_allowance") == Decimal(pay)


@pytest.mark.parametrize(
    ("month", "episode", "year"),
    [
        (5, _ill(), 2026),
        (7, _ill(), 2027),
        (7, _ill(SeriousIllnessKind.ONCOLOGICAL), 2026),
        (7, _ill(None), 2026),
    ],
    ids=["inside-180-days", "month-nineteen", "another-diagnosis", "none-stated"],
)
def test_no_sum_outside_the_clause(
    month: int, episode: SicknessEpisode, year: int
) -> None:
    """The paid days, the end of the eighteen months, another illness."""
    assert not items(
        run(month, episode, year=year, employment=_SERVICE), "_daily_allowance"
    )


def test_the_sum_bears_its_own_contributions_alone() -> None:
    """July 2026: 15.49 less 9.75667% of 15, 1.46; no minimum base of a month."""
    assert run(7, _ill()).period_net == Decimal("14.03")
    assert run(7, _ill(None)).period_net == Decimal(0)


def test_a_discharge_keeps_the_job_six_months_more() -> None:
    """Discharged on 20 March 2027: to 20 September, 15.49 x 20 / 30 = 10.33."""
    ill = _ill(discharged=date(2027, 3, 20))

    assert amount(
        run(9, ill, year=2027, employment=_SERVICE), "_daily_allowance"
    ) == Decimal("10.33")
    assert not items(run(10, ill, year=2027, employment=_SERVICE), "_daily_allowance")
