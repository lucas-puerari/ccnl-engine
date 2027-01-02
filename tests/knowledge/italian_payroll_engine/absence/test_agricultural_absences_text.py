"""Operai agricoli e florovivaisti: sickness, injury and the paid leaves.

R is the renewal of 28 May 2026, C the CCNL of 23 May 2022 (PDF pages).

- Art. 62 (R p. 38-39), florovivaisti: in sickness "il 25% del salario giornaliero
  contrattuale" on top of INPS; in an injury the wage of the days without INAIL and
  the difference up to the whole wage.  Art. 61 (R p. 37), agricoli: the place alone;
  art. 63 (C p. 62-63) leaves the top-up to the provincial Casse.
- Art. 39 (R p. 23): fifteen days of marriage leave; two days for a birth; three days
  for each bereavement; eight hours a year for the old parents; four hours a year for
  the permit of stay.  Art. 40 (R p. 24): 150 hours in three years.
- Art. 79 (R p. 47): the fine of a florovivaista.

Area 2 hired in January 2020, March 2026: 1,364.33 a month and 1,401.29 for a
florovivaista, with one more 26th for San Giuseppe.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    GenderViolenceLeaveEvent,
    InsuredPermitKind,
    SicknessEpisode,
    StudyPermitEvent,
    StudyPermitKind,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    FLOWERS,
    PART_TIME,
    agri_run,
    otd_run,
    posted,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_DAY = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("sector", "waiting", "top_up"),
    [("agricoli", "94.45", "0"), (FLOWERS, "97.01", "204.90")],
)
def test_a_month_of_injury(sector: str, waiting: str, top_up: str) -> None:
    """2 to 31 March: 60% by law on three days, 1,364.33 / 26 x 3 x 60% = 94.45.

    Florovivaisti 1,401.29 / 26 x 3 x 60% = 97.01 and, on 22 days of pay and 26 of
    INAIL from 6 March, the contractual wage of 1 February, 1,401.29 / 26 = 53.90, x
    22 = 1,185.80 less 60% of the average pay, 1,401.29 / 169 x 39 / 6 x 14 / 12 x
    26 x 60% = 980.90: 204.90.
    """
    found = posted(agri_run(WorkInjuryEvent(_DAY, date(2026, 3, 31)), sector=sector))

    assert found["evt0_crnz"] == D(waiting)
    assert found.get("evt0_intg", D(0)) == D(top_up)


def test_the_injury_of_a_fixed_term_florovivaista() -> None:
    """The same difference without increments, the terzo elemento in the INAIL pay.

    52.59 x 22 = 1,156.98 less 1,367.21 / 169 x 39 / 6 x 1.3044 x 26 x 60% =
    1,070.03: 86.95.  An agricolo has the three days of the law alone.
    """
    injury = WorkInjuryEvent(_DAY, date(2026, 3, 31))

    assert posted(otd_run("20", injury, sector=FLOWERS))["evt0_intg"] == D("86.95")
    assert "evt0_intg" not in posted(otd_run("20", injury))


def test_the_sickness_of_a_florovivaista() -> None:
    """2 to 15 March: 53.90 with the increments x 25%, 40.43 on 3 days, 148.23 on 11."""
    ill = SicknessEpisode(
        "a",
        _DAY,
        date(2026, 3, 15),
        inps_recognized=True,
        contractual_daily_wage_by_year={2026: D("53.90")},
    )
    found = posted(agri_run(ill, sector=FLOWERS))

    assert found["evt0_intg"] + found["evt0_crnz"] == D("188.66")


def test_the_sickness_of_an_agricolo_is_topped_up_by_the_cassa() -> None:
    """Art. 61: no amount of the firm, INPS alone."""
    ill = SicknessEpisode("a", _DAY, date(2026, 3, 15), inps_recognized=True)

    assert not {"evt0_intg", "evt0_crnz"} & posted(agri_run(ill)).keys()


def test_the_firm_advances_the_indemnity_of_inps() -> None:
    """Art. 65 (R p. 41): 2 to 15 March, nine working days from the fourth.

    1,364.33 / 26 x 9 = 472.27, half of it 236.14; INPS pays a fixed-term worker.
    """
    ill = SicknessEpisode("a", _DAY, date(2026, 3, 15), inps_recognized=True)

    assert posted(agri_run(ill))["evt0_inps"] == D("236.14")
    assert "evt0_inps" not in posted(otd_run("80", ill))


def test_a_day_of_the_leave_of_a_victim_of_violence() -> None:
    """Art. 70 (R p. 45) sends to the law: the last pay, advanced for INPS.

    A 26th off, 52.47, and 1,364.33 x 14 / 12 / 30 = 53.06 paid.
    """
    found = posted(agri_run(GenderViolenceLeaveEvent((date(2026, 3, 10),))))

    assert (found["evt0_abs"], found["evt0_inps"]) == (D("52.47"), D("53.06"))


def test_the_marriage_leave() -> None:
    """Fifteen days of September: the month whole, 1,398.09 + 34.08."""
    days = tuple(date(2026, 9, day) for day in range(7, 22))
    wedding = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)

    assert agri_run(wedding, month=9).period_gross == D("1432.17")


@pytest.mark.parametrize(
    ("hours", "days", "last", "deducted"),
    [
        ("24", 3, 10, "165.25"),
        ("16", 2, 9, "110.17"),
        ("8", 1, 8, "55.08"),
        ("2", None, 8, "16.95"),
        ("6.5", None, 8, "55.08"),
        ("3", None, 8, "25.42"),
        ("11", None, 9, "93.22"),
        ("4", None, 8, "33.90"),
        ("12.5", None, 9, "105.93"),
    ],
    ids=[
        "bereavement",
        "birth",
        "old-parents",
        "permit-of-stay",
        "training",
        "assembly",
        "union-officer",
        "union-delegate",
        "safety-representative",
    ],
)
def test_a_paid_leave_keeps_the_month_whole(
    hours: str, days: int | None, last: int, deducted: str
) -> None:
    """September is paid whole; the same time without a right is deducted.

    Of the 200 hours of training in three years (art. 38, C p. 42), the 13 a year of
    assembly (art. 85, C p. 75), 11 and 4 a month of union permits (art. 86), 3 days
    a year of the Agrifondo assembly (art. 87, C p. 76: the bereavement's case) and
    the 6.5, 12.5 or 20.5 a year of the safety representative (Allegato 6, C pp.
    102-103).

    Days at a 26th of 1,432.17, hours at 1,432.17 / 169 = 8.474379.
    """
    unpaid = AbsenceEvent(
        date(2026, 9, 8),
        D(hours),
        end_date=date(2026, 9, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=True,
    )

    assert agri_run(month=9).period_gross == D("1432.17")
    assert posted(agri_run(unpaid, month=9))["evt0"] == D(deducted)


@pytest.mark.parametrize(
    ("before", "worker"), [(142, {}), (84, PART_TIME)], ids=["whole", "part-time"]
)
def test_the_hours_of_study(before: int, worker: dict[str, Any]) -> None:
    """Eight hours to the last of the 150, or of 150 x 24 / 39 = 92, stay paid."""

    def study(taken: int) -> StudyPermitEvent:
        return StudyPermitEvent(_DAY, StudyPermitKind.RIGHT_TO_STUDY, D(8), D(taken))

    whole = agri_run(**worker).period_gross
    assert agri_run(study(before), **worker).period_gross == whole
    with pytest.raises(InvalidInputError, match="the CCNL pays"):
        agri_run(study(before + 1), **worker)


@pytest.mark.parametrize(
    ("sector", "fine", "withheld"),
    [(FLOWERS, "10", "10"), (FLOWERS, "30", "26.95"), ("agricoli", "30", "30")],
    ids=["below", "half-a-day", "agricoli-the-law-alone"],
)
def test_the_fine_of_a_florovivaista(sector: str, fine: str, withheld: str) -> None:
    """Art. 79 (R p. 47), half a day: (1,367.21 + 34.08) / 26 / 2 = 26.95."""
    fined = agri_run(DisciplinaryFineEvent(_DAY, D(fine)), sector=sector)

    assert amounts(fined, "disciplinary_fine") == [D(withheld)]
    assert fined.period_gross == agri_run(sector=sector).period_gross


def test_the_sickness_of_a_florovivaista_topped_up_by_the_cassa() -> None:
    """Art. 62 (R p. 39): where the Cassa pays the indemnity, the firm pays none."""
    ill = SicknessEpisode("a", _DAY, date(2026, 3, 15), inps_recognized=True)
    member = {"extra_legem_fund_member": True}

    found = posted(agri_run(ill, sector=FLOWERS, firm=member))

    assert found["evt0_inps"] > 0
    assert not {"evt0_intg", "evt0_crnz"} & found.keys()


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2026, 1, 1), "188.66"),
        (date(2026, 2, 1), "175.18"),
        (date(2026, 3, 1), "0"),
    ],
    ids=["fourteen-days", "from-the-thirty-first", "within-thirty-days"],
)
def test_the_sickness_of_a_fixed_term_florovivaista(hired: date, paid: str) -> None:
    """Art. 62 (R p. 39): 25% of 53.90 from the 31st day from the hire.

    2 to 15 March, 13.475 a day: 14 days, 188.66 as the two lines round; hired on 1
    February the 2 March is the 30th day, 13 days, 175.18; hired on 1 March none.
    """
    ill = SicknessEpisode(
        "a",
        _DAY,
        date(2026, 3, 15),
        inps_recognized=True,
        contractual_daily_wage_by_year={2026: D("53.90")},
    )
    found = posted(
        otd_run(
            "80",
            ill,
            sector=FLOWERS,
            employment_period=EmploymentPeriod(hired),
        )
    )

    assert found.get("evt0_intg", D(0)) + found.get("evt0_crnz", D(0)) == D(paid)
