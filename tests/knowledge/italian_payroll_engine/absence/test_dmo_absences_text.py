"""DMO arts. 137, 170, 172, 174 and 193: what an absence is paid.

Testo Unico of 29 September 2025, level IV hired in 2020: 1,823.00 a month,
1,823.00 / 26 = 70.1154 a day.

- Art. 193 (PDF p. 58): the quota of a day is a 26th "in tutti i casi", and
  art. 219 c. 3 (p. 62) deducts as many quotas as the days of absence: 17
  working days of July 2026, which has 27, are 17 x 70.1154 = 1,191.96.
- Art. 170 c. 6 (p. 52): "Le indennità a carico del datore di lavoro non sono
  dovute se l'INPS non corrisponde per qualsiasi motivo l'indennità".  Ill
  from Monday 2 to Friday 13 March 2026, denied: the three waiting days are
  3 x 70.1154 = 210.35 and nothing follows.
- "Se l'indennità stessa è corrisposta dall'INPS in misura ridotta, il datore
  di lavoro non è tenuto ad integrare la parte di indennità non corrisposta":
  in hospital without dependants INPS pays two fifths, and the top-up stays
  the one of an illness at home: 75% of eight days, 420.69, less the INPS
  280.46 / (1 - 0.0975667) = 310.78, 109.91.
- Art. 174 (p. 53): a holiday in the illness or the injury reaches 100% of the
  retribuzione di fatto.  Ill from 30 March to 10 April 2026, Easter Monday is
  the eighth day: 70.1154 less the INPS 35.0577 is 35.06, where the 75% net
  gives 52.5865 - 38.8479 = 13.74; the April top-up is 109.91 + 21.32, 131.22
  with the rounding of the lines.
- Art. 172 (p. 53): 60%, 90% and 100% of the net daily pay, 80% and 90% for the
  apprentices (c. 5); after the 180th day no pay accrues (c. 3), so the ratei
  of the 13th stop: injured on 1 January 2026, day 180 is 29 June, and the
  13th of a whole year of injury is 6/12 of 1,292.46.
- Art. 137 c. 3 (p. 44): "Nulla è dovuto ad alcun titolo" for a holiday in a
  disciplinary suspension or an unjustified absence.  Sunday 1 November 2026
  is Ognissanti and the day of the 4 November: 2 x 1,858.00 / 26 = 142.92, or
  nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment, PeriodFacts
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_HIRED = date(2020, 1, 1)
_WORK = load_ccnl("dmo-federdistribuzione").work_rules
_ABSENCE = None if _WORK is None else _WORK.insured_absence
_INJURY = None if _ABSENCE is None else _ABSENCE.injury


def _run(event: WorkEvent, month: int) -> PeriodResult:
    return commercio_run(
        event,
        month=month,
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )


def _paid(event: WorkEvent, month: int) -> dict[str, Decimal]:
    """Return the amounts of the event by the suffix of their item.

    Returns:
        ``crnz`` the waiting days, ``intg`` the top-up, ``inps`` the indemnity.
    """
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in _run(event, month).pay_items
        if "_evt0_" in i.item_id and not i.item_id.endswith("_abs")
    }


def test_an_absence_deducts_a_quota_a_day() -> None:
    """17 days of a month of 27: 17/26 of the pay."""
    absence = AbsenceEvent(
        date(2026, 7, 1),
        Decimal(136),
        end_date=date(2026, 7, 20),
        working_days=17,
        no_pay_due=False,
        suspends_accrual=False,
    )

    assert _run(absence, 7).unpaid_absence_deduction == Decimal("1191.96")


def test_the_illness_inps_denies() -> None:
    """The three waiting days alone."""
    episode = SicknessEpisode(
        "s", date(2026, 3, 2), date(2026, 3, 13), inps_recognized=False
    )

    assert _paid(episode, 3) == {"crnz": Decimal("210.35")}


def test_a_hospital_stay_without_dependants() -> None:
    """The part INPS leaves out is not made up."""
    span = (date(2026, 3, 2), date(2026, 3, 13))
    stay = SicknessEpisode(
        "s",
        *span,
        inps_recognized=True,
        inps_base=InpsSicknessBase(
            theoretical_pay=Decimal(1823), recurring_annual=Decimal(0), paid_days=26
        ),
        hospital_stays=(span,),
        has_dependants=False,
    )

    assert _paid(stay, 3)["intg"] == Decimal("109.91")


def test_the_holiday_in_an_illness() -> None:
    """Easter Monday at the whole gross quota."""
    episode = SicknessEpisode("s", date(2026, 3, 30), date(2026, 4, 10))

    assert _paid(episode, 4)["intg"] == Decimal("131.22")


@pytest.mark.parametrize(
    ("apprentice", "expected"),
    [
        (False, [(4, "0.90"), (20, "1"), (180, "0")]),
        (True, [(4, "0.80"), (20, "0.90"), (180, "0")]),
    ],
    ids=["qualified", "apprentice"],
)
def test_the_measures_of_an_injury(
    *, apprentice: bool, expected: list[tuple[int, str]]
) -> None:
    """60% carenza, then the bands up to the 180th day."""
    assert _INJURY is not None
    rules = _INJURY.for_worker(apprentice=apprentice)

    assert rules.carenza_rate == Decimal("0.60")
    assert [(b.day_from, b.rate) for b in rules.integration_bands] == [
        (day, Decimal(rate)) for day, rate in expected
    ]


def test_an_injury_past_the_180th_day() -> None:
    """June: the top-up of the days to the 29th, whatever comes after."""
    long, short = (
        _paid(WorkInjuryEvent(date(2026, 1, 1), end), 6)
        for end in (date(2026, 8, 31), date(2026, 6, 29))
    )

    assert long["intg"] == short["intg"] == Decimal("6.81")


def test_a_holiday_in_an_injury() -> None:
    """Hurt on 20 March 2026, back on 16 April: 27.90 without Easter Monday."""
    injury = WorkInjuryEvent(date(2026, 3, 20), date(2026, 4, 15))

    assert _paid(injury, 4)["intg"] == Decimal("47.38")


@pytest.mark.parametrize(
    ("ended_on", "paid"),
    [(date(2026, 6, 29), "1292.46"), (date(2026, 12, 31), "646.23")],
    ids=["ends-on-day-180", "whole-year"],
)
def test_no_rateo_after_the_180th_day(ended_on: date, paid: str) -> None:
    """The paga base of the 13th, whole or six twelfths."""
    injury = (WorkInjuryEvent(date(2026, 1, 1), ended_on),)
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="dmo-federdistribuzione",
                level_code="IV",
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                contract_type=Permanent(),
                tfr_treasury_fund=False,
                employment_period=EmploymentPeriod(started_on=_HIRED),
            ),
            employer=EMPLOYER,
            current_year=employment_only(),
            periods={
                month: PeriodFacts(events=injury)
                for month in range(1, ended_on.month + 1)
            },
        )
    )

    assert [
        i.amount
        for r in year.period_results
        if r.run is not None and str(r.run.run_id) == "2026-12-thirteenth"
        for i in r.pay_items
        if i.item_id.startswith("base_salary_")
    ] == [Decimal(paid)]


@pytest.mark.parametrize(
    ("reason", "owed"),
    [
        ("disciplinary_suspension", "0"),
        ("unjustified_absence", "0"),
        ("imputable_to_worker", "0"),
        ("unpaid_leave", "142.92"),
    ],
    ids=["suspended", "unjustified", "imputable", "another-reason"],
)
def test_the_holidays_of_a_disciplinary_suspension(reason: str, owed: str) -> None:
    """Two quotas of November, or none in an absence the worker causes."""
    absence = AbsenceEvent(
        date(2026, 11, 1),
        Decimal(16),
        end_date=date(2026, 11, 3),
        working_days=2,
        reason=reason,
    )
    paid = [
        i.amount
        for i in _run(absence, 11).pay_items
        if i.item_id.startswith("sunday_holiday")
    ]

    assert sum(paid, Decimal(0)) == Decimal(owed)
