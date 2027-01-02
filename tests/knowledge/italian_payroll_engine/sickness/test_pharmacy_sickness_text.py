"""Private pharmacies, sickness: arts. 11 f, 15 c. 10, 43, 44 and 45.

CCNL of 7 September 2021, PDF pp. 11, 13 and 20-21.  Art. 44: 100% of the daily
quota for three days, 80% from day 4 to day 20, 100% from day 21, INPS included;
the quota follows "i criteri adottati dall'INPS e dall'INAIL": a thirtieth, art. 57
leaving art. 44 out of the divisor 26.

Level 4 with one increment: 1,017.02 + 20.65 + 515.40 + 10.33 = 1,563.40 in an urban
pharmacy, 976.33 in place of 1,017.02, so 1,522.71, in a subsidised rural one.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    HIRED,
    STEPPED,
    both,
    pharmacist,
    pharmacy_run,
    total,
)

_TOP_UP = "evt0_intg"
_WAITING = "evt0_crnz"
_INPS = "evt0_inps"


def _sick(
    first: date, last: date, *, recognized: bool | None = None
) -> SicknessEpisode:
    return SicknessEpisode("s", first, last, inps_recognized=recognized)


@both("1281.98", "1248.61")
def test_four_weeks_of_sickness(ccnl: str, amount: Decimal) -> None:
    """1 to 28 April: 3 + 17 x 0.80 + 8 = 24.6 thirtieths of the month.

    1,563.40 / 30 x 24.6 = 1,281.99, a cent less for the rounding of the parts.
    """
    worker = pharmacist(ccnl, hired=STEPPED)
    result = pharmacy_run(worker, 4, _sick(date(2026, 4, 1), date(2026, 4, 28)))

    assert total(result, _TOP_UP, _WAITING, _INPS) == amount


@both("156.34", "152.27")
def test_inps_refuses_the_indemnity(ccnl: str, amount: Decimal) -> None:
    """Art. 44, last paragraph: the top-up is not due, the three days stay.

    "Le indennità a carico del datore di lavoro non sono dovute se l'INPS non
    corrisponde per qualsiasi motivo l'indennità": 1,563.40 / 30 x 3 = 156.34.
    Declared reading: INPS never pays the three waiting days.
    """
    worker = pharmacist(ccnl, hired=STEPPED)
    event = _sick(date(2026, 4, 1), date(2026, 4, 28), recognized=False)
    result = pharmacy_run(worker, 4, event)

    assert total(result, _TOP_UP, _WAITING, _INPS) == amount


@both("179.99", "175.24")
def test_the_probation_leaves_the_indemnity_of_inps_alone(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 43 is of "il lavoratore non in prova".

    1 to 10 April, no increment: seven days of INPS at 50%, 1,542.75 / 30 x 3.5.
    """
    hired = date(2026, 3, 1)
    worker = replace(
        pharmacist(ccnl, hired=hired),
        employment_period=EmploymentPeriod(hired, probation_until=date(2026, 4, 14)),
    )
    result = pharmacy_run(worker, 4, _sick(date(2026, 4, 1), date(2026, 4, 10)))

    assert total(result, _INPS) == amount
    assert total(result, _TOP_UP, _WAITING) == 0


@both("517.18", "504.06")
def test_the_hundred_and_eighty_days_roll_over_the_new_year(
    ccnl: str, amount: Decimal
) -> None:
    """From 1 November 2025, day 180 is 29 April 2026: no top-up after it.

    Three increments, 1,604.70 a month: 29 days of April at 100% less the two
    thirds of INPS, 1,604.70 / 30 x 29 x 0.3334 = 517.17, a cent more for the
    rounding of the parts; nothing in May.
    """
    worker = pharmacist(ccnl, hired=date(2020, 1, 1))
    event = _sick(date(2025, 11, 1), date(2026, 5, 31))

    assert total(pharmacy_run(worker, 4, event), _TOP_UP) == amount
    assert total(pharmacy_run(worker, 5, event), _TOP_UP) == 0


@both("192.60", "187.72")
def test_a_vertical_part_time_has_its_days_in_proportion(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 15 c. 10: 180 days x 24 / 40 hours = 108, to 18 April 2026.

    The clause names the days worked, 3 of 5: the same share with days of 8 hours.

    Three days a week from 1 January 2020: 962.82 a month at level 4 with three
    increments; the top-up of April is 962.82 x 0.3334 x 18 / 30.
    """
    day = Decimal(8)
    off = Decimal(0)
    worker = replace(
        pharmacist(ccnl, hired=date(2020, 1, 1)),
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=WorkPattern((day, day, day, off, off, off, off)),
    )
    result = pharmacy_run(worker, 4, _sick(date(2026, 1, 1), date(2026, 4, 30)))

    assert total(result, _TOP_UP) == amount


@both("142.14", "138.54")
def test_an_apprentice_has_the_same_treatment(ccnl: str, amount: Decimal) -> None:
    """Art. 11 f: "l'integrale trattamento economico-normativo".

    Month 20 of a commesso, at the pay of level 5, 1,421.37 and 1,385.41: three
    waiting days at 1/30.
    """
    worker = replace(pharmacist(ccnl, hired=HIRED), contract_type=Apprentice(19))
    result = pharmacy_run(worker, 4, _sick(date(2026, 4, 1), date(2026, 4, 3)))

    assert total(result, _WAITING) == amount


@both("1563.40", "1522.71")
def test_the_leave_after_the_180_days_is_unpaid(ccnl: str, amount: Decimal) -> None:
    """Art. 45: up to 120 days more, "«aspettativa» senza retribuzione"."""
    event = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        reason="leave_after_comporto",
    )
    result = pharmacy_run(pharmacist(ccnl, hired=STEPPED), 3, event)

    assert result.unpaid_absence_deduction == amount
