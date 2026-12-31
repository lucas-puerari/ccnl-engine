"""Portieri Confedilizia: injury, maternity, violence and parental hours.

Agreement of 30 October 2025.  Art. 112 c. 2 (PDF p. 70): "Dagli infortuni
verificatisi a partire dal 1° gennaio 2026, il datore di lavoro sarà tenuto ad
anticipare al lavoratore, per conto INAIL, l'indennità temporanea assoluta
dovuta".  Art. 95 (p. 63): in the maternity leave the INPS indemnity alone.  Art.
91 (p. 62): the leave of the victims of violence, advanced by the employer, and
three further months "senza maturazione di alcun istituto retributivo".  Art. 79
c. 4 (p. 56): a holiday of an injury or a maternity reaches 1/26 of the month.
Art. 100 (pp. 64-65): parental leave by the hour, paid by the law.

An A3 with two scatti has 1,379.32 a month, 53.0508 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveTaken,
    WorkInjuryEvent,
)
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_APRIL = tuple(day for n in range(1, 31) if (day := date(2026, 4, n)).weekday() != 6)


def test_an_injury_of_2026() -> None:
    """Hurt on 1 April: the day, three at 60% and sixteen at 60% of INAIL.

    - Sixteen working days leave the pay: 848.81.
    - The three days after it at 60% are the employer's: 95.49.
    - INAIL counts 7.5 hours a day, 45 over six days, at 7.0734 with the
      thirteenth: 7.5 x 7.0734 x 13 / 12 = 57.47 a day; 16 x 34.483 = 551.73.
    - Easter Monday reaches 53.05: 53.05 - 34.48 = 18.57.
    """
    result = month("A3", 4, WorkInjuryEvent(date(2026, 4, 1), date(2026, 4, 20)))

    assert item(result, "2026-04-regular_evt0_abs") == Decimal("848.81")
    assert item(result, "2026-04-regular_evt0_crnz") == Decimal("95.49")
    assert item(result, "2026-04-regular_evt0_inail") == Decimal("551.73")
    assert item(result, "2026-04-regular_evt0_intg") == Decimal("18.57")


def test_an_injury_of_2025() -> None:
    """Hurt on 20 December 2025: INAIL pays January, the employer the holidays.

    Seventeen days leave the pay, 901.87; 1 and 6 January reach 53.05 each
    beside 34.48 of INAIL: 37.13.
    """
    injury = WorkInjuryEvent(date(2025, 12, 20), date(2026, 1, 20))

    result = month("A3", 1, injury)

    assert item(result, "2026-01-regular_evt0_abs") == Decimal("901.87")
    assert item(result, "2026-01-regular_evt0_inail") is None
    assert item(result, "2026-01-regular_evt0_intg") == Decimal("37.13")


def test_a_month_of_maternity() -> None:
    """INPS pays 80% of 1,379.32 x 13 / 12 / 30 = 49.809, 39.847 on 30 days.

    Easter Monday and 25 April reach 53.05: 13.20 each.
    """
    leave = MaternityLeaveEvent(date(2026, 4, 1), date(2026, 8, 31))

    result = month("A3", 4, leave)

    assert item(result, "2026-04-regular_evt0_abs") == Decimal("1379.32")
    assert item(result, "2026-04-regular_evt0_inps") == Decimal("1195.41")
    assert item(result, "2026-04-regular_evt0_intg") == Decimal("26.40")


def test_the_leave_of_the_victims_of_violence() -> None:
    """INPS pays the whole last pay, 49.809 a day on the 26 days of April."""
    result = month("A3", 4, GenderViolenceLeaveEvent(days=_APRIL))

    assert item(result, "2026-04-regular_evt0_abs") == Decimal("1379.32")
    assert item(result, "2026-04-regular_evt0_inps") == Decimal("1295.03")


def test_the_three_further_months_mature_nothing() -> None:
    """April is unpaid: no pay, no TFR, no ferie, no permits."""
    leave = AbsenceEvent(
        date(2026, 4, 1),
        Decimal(195),
        end_date=date(2026, 4, 30),
        working_days=26,
        reason="gender_violence_extension",
    )

    result = month("A3", 4, leave)

    assert item(result, "2026-04-regular_evt0") == Decimal("1379.32")
    assert item(result, "tfr_") in {None, Decimal(0)}
    assert all(not b.accrued for b in result.leave_balances)


def test_two_half_days_of_parental_leave() -> None:
    """Two half days are a day: 53.05 leaves the pay, INPS pays 80% of 49.809.

    The employer of the building has no agreement of its own on the hours.
    """
    halves = tuple(LeaveHours(date(2026, 4, n), Decimal("3.75")) for n in (14, 15))
    leave = HourlyParentalLeaveEvent(
        halves,
        date(2026, 1, 10),
        ParentalLeaveTaken(0, 0, 0),
        Decimal("7.5"),
        local_hourly_agreement=False,
    )

    result = month("A3", 4, leave)

    assert item(result, "2026-04-regular_evt0_abs") == Decimal("53.05")
    assert item(result, "2026-04-regular_evt0_inps") == Decimal("39.85")
    # The pay of the month before was not stated: the run says which pay it used.
    (notice,) = [i for i in result.issues if "parental" in i.code or "ccnl" in i.code]
    assert notice.code == "parental_leave_run_pay_fallback"
    assert not notice.blocks
