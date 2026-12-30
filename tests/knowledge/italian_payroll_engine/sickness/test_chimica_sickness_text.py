"""Chimica art. 31 B-C (CCNL 2018, PDF pp. 87-89; 2025, pp. 36-37).

"intera retribuzione netta per tre mesi e [...] metà di essa per successivi
cinque mesi, se ha un'anzianità di servizio fino a tre anni"; four and six up
to six years, five and seven beyond.  Contracts up to nine months, one, two
and three years, and the apprentices: 30, 45, 60 and 75 days in full, as many
at half.  The post is kept 8, 10 and 12 months, or 60, 90, 120 and 150 days.

INPS pays the impiegati of the industry nothing, so the pay is the employer's:
D1 2,360.26 to June 2026, half 1,180.13, and 2,420.26 from July, half 1,210.13.
Sick from 1 January 2026, April has the days 91 to 120, June 152 to 181,
September 244 to 273.  Sick from 1 July 2026, September has the days 63 to 92:

- a year: half to the 90th, 28 September: 20 days of eight hours are
  2,420.26 x 160 / 175 = 2,212.81, half 1,106.41, then nothing;
- nine months: nothing from the 61st; two years: half to the 120th.

A treatment starts anew from the 15th day in hospital: of a September in
hospital the ten days to the 14th are at half, 2,420.26 - 553.20 = 1,867.06.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import FixedTerm, Permanent, WorkerCategory
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL, month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_YEAR = (date(2026, 1, 1), date(2026, 12, 31))
_PERMANENT = Permanent()
_JULY = (date(2026, 7, 1), date(2026, 10, 31))


def _paid(
    number: int,
    days: tuple[date, date],
    hired: date,
    *,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    stays: tuple[tuple[date, date], ...] = (),
    contract_type: FixedTerm | Permanent = _PERMANENT,
) -> Decimal:
    episode = SicknessEpisode("s", *days, has_dependants=True, hospital_stays=stays)
    result = month(
        number,
        hired=hired,
        events=(episode,),
        employment={"category": category, "contract_type": contract_type},
    )
    kinds = ("sickness_item", "sickness_inps_item")
    return sum((i.amount for i in result.pay_items if i.kind in kinds), Decimal(0))


def _treatment(
    episode: SicknessEpisode, worker: SicknessWorker, *earlier: SicknessEpisode
) -> CumulativeTreatment:
    rules = load_ccnl(CCNL).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    return CumulativeTreatment(
        rules.sickness_rules, rules.sickness_rules.cumulation, episode, earlier, worker
    )


@pytest.mark.parametrize(
    ("hired", "april", "june", "september"),
    [
        (date(2025, 1, 1), "1180.13", "1180.13", "0"),
        (date(2022, 1, 1), "2360.26", "1180.13", "1210.13"),
        (date(2019, 1, 1), "2360.26", "1180.13", "1210.13"),
    ],
    ids=["to-three-years", "to-six-years", "beyond"],
)
def test_the_months_at_full_and_at_half(
    hired: date, april: str, june: str, september: str
) -> None:
    """Three, four and five months whole; past eight the pay ends."""
    paid = [_paid(number, _YEAR, hired) for number in (4, 6, 9)]

    assert paid == [Decimal(april), Decimal(june), Decimal(september)]


@pytest.mark.parametrize(
    ("contract", "september"),
    [
        (FixedTerm(planned_months=9), "0"),
        (FixedTerm(planned_months=12), "1106.41"),
        (FixedTerm(planned_months=24), "1210.13"),
    ],
    ids=["nine-months", "a-year", "two-years"],
)
def test_the_pay_of_a_fixed_term(contract: FixedTerm, september: str) -> None:
    """The third month of a sickness from July."""
    paid = _paid(9, _JULY, date(2026, 3, 1), contract_type=contract)

    assert paid == Decimal(september)


@pytest.mark.parametrize(
    ("day", "rate"),
    [(75, "1"), (76, "0.5"), (150, "0.5"), (151, "0")],
)
def test_the_days_of_an_apprenticeship_of_three_years(day: int, rate: str) -> None:
    """75 days whole and 75 at half."""
    apprentice = SicknessWorker(apprentice=True, contract_months=36)
    treatment = _treatment(SicknessEpisode("s", *_YEAR), apprentice)
    on = _YEAR[0] + timedelta(days=day - 1)

    assert treatment.day(day, on).rate == Decimal(rate)


def test_a_long_stay_in_hospital_starts_the_treatment_anew() -> None:
    """From the 15th day of the stay the pay is whole again."""
    stay = ((date(2026, 9, 1), date(2026, 9, 30)),)
    paid = _paid(9, (date(2026, 6, 1), date(2026, 9, 30)), date(2025, 1, 1), stays=stay)

    assert paid == Decimal("1867.06")


def test_the_net_of_an_operaio_is_the_one_of_a_worked_month() -> None:
    """INPS pays from the fourth day and the employer the rest of the net."""
    episode = SicknessEpisode(
        "s",
        date(2026, 7, 6),
        date(2026, 7, 17),
        has_dependants=True,
        hospital_stays=(),
    )
    operaio = {"category": WorkerCategory.OPERAIO}
    sick = month(7, events=(episode,), employment=operaio).period_net

    worked = month(7, employment=operaio).period_net
    assert abs(sick - worked) <= Decimal("0.05")


@pytest.mark.parametrize(
    ("earlier", "rate"),
    [
        ((date(2026, 1, 1), date(2026, 3, 31)), "1"),
        ((date(2026, 2, 1), date(2026, 5, 1)), "0.5"),
        ((date(2025, 1, 1), date(2025, 7, 31)), "1"),
    ],
    ids=["four-months-well", "three-months-well", "twelve-months-from-the-end"],
)
def test_the_treatment_after_an_earlier_sickness(
    earlier: tuple[date, date], rate: str
) -> None:
    """Ninety days or more used; a new sickness on 3 August 2026."""
    day = date(2026, 8, 3)
    treatment = _treatment(
        SicknessEpisode("new", day, date(2026, 8, 31)),
        SicknessWorker(),
        SicknessEpisode("old", *earlier),
    )

    assert treatment.day(1, day).rate == Decimal(rate)


@pytest.mark.parametrize(
    ("worker", "days"),
    [
        (SicknessWorker(fixed_term=True, contract_months=9), 60),
        (SicknessWorker(fixed_term=True, contract_months=12), 90),
        (SicknessWorker(fixed_term=True, contract_months=24), 120),
        (SicknessWorker(apprentice=True, contract_months=36), 150),
        (SicknessWorker(), 240),
        (SicknessWorker(disabled=True), 312),
    ],
    ids=["nine-months", "a-year", "two-years", "apprentice", "permanent", "disabled"],
)
def test_the_days_the_post_is_kept(worker: SicknessWorker, days: int) -> None:
    """A certified disability adds 30% (2025, p. 36): 240 x 1.3 = 312."""
    treatment = _treatment(SicknessEpisode("s", *_YEAR), worker)

    assert treatment.comporto_limit() == days
