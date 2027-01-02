"""Distribuzione cooperativa, renewal of 29 March 2024 (CNEL 183889): family.

Art. 169 c. 9, p. 64: maternity reaches "il 100% della retribuzione mensile
netta [...] salvo che l'indennità economica dell'INPS non raggiunga un importo
superiore"; art. 173 c. 4, p. 68: the holidays inside it reach the whole daily
pay; "Il primo anno con il tuo bambino", p. 67: one more month of the mother at
"30% della mensilità lorda"; "Permessi per paternità", p. 68: one more month of
the father "con la stessa indennità prevista per legge"; art. 172, p. 67:
ten more days of the father at 100%; p. 21: 90 more days of the women victims of
violence at 100%.

Level 4: 1,764.02 a month, 67.8469 a day.  The INPS base holds the twelfths of
the 13th and the 14th: 1,764.02 x 14 / 12 / 30 = 68.6008 a day.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import (
    amount,
    items,
    run,
)

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")

_MATERNITY = MaternityLeaveEvent(date(2026, 2, 1), date(2026, 7, 1))
#: Ten working days, 2 to 13 March 2026.
_TEN = tuple(
    day
    for day in (date(2026, 3, 2) + timedelta(days=n) for n in range(12))
    if day.weekday() < 5
)


def _parental(
    shared_days: int,
    *,
    ended_on: date = date(2026, 4, 30),
    by_father: bool | None = False,
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        started_on=date(2026, 4, 1),
        ended_on=ended_on,
        child_born_on=date(2025, 8, 1),
        taken=ParentalLeaveTaken(
            own_days=90, enhanced_days=90, shared_days=shared_days
        ),
        topped_up_days_before=0,
        taken_by_father=by_father,
    )


def test_an_indemnity_above_the_net_pay_gets_no_top_up() -> None:
    """March: INPS 68.6008 x 31 x 80% = 1,701.30, more than the net 1,517.33."""
    result = run(3, _MATERNITY)

    assert amount(result, "_evt0_inps") == Decimal("1701.30")
    assert not items(result, "_intg")
    assert result.period_net > run(3).period_net


def test_a_short_month_is_topped_up_to_the_net_pay() -> None:
    """February: INPS 68.6008 x 28 x 80% = 1,536.66, below the net pay.

    The indemnity bears no contributions (9.75667% on the worker): it stands for
    1,536.66 / 0.9024333 = 1,702.80 of pay, and 1,764.02 - 1,702.80 = 61.22.
    """
    result = run(2, _MATERNITY)

    assert amount(result, "_evt0_inps") == Decimal("1536.66")
    assert amount(result, "_evt0_intg") == Decimal("61.22")


def test_a_holiday_in_maternity_reaches_the_daily_pay() -> None:
    """2 June 2026: 67.85 less the 54.88 of INPS, 68.6008 x 80%: 12.97."""
    assert amount(run(6, _MATERNITY), "_evt0_intg") == Decimal("12.97")


@pytest.mark.parametrize("leave", ["maternity", "parental"])
def test_the_fourteenth_stays_whole_after_a_leave(leave: str) -> None:
    """Art. 169 c. 6 and art. 170, pp. 63 and 65: the 14th of June is 1,764.02."""
    events = {
        "maternity": (2, _MATERNITY),
        "parental": (
            3,
            ParentalLeaveEvent(
                started_on=date(2026, 3, 1),
                ended_on=date(2026, 3, 31),
                child_born_on=date(2025, 8, 1),
                taken=ParentalLeaveTaken(own_days=0, enhanced_days=0, shared_days=0),
            ),
        ),
    }
    first, event = events[leave]
    state = None
    for month in range(1, 6):
        inside = month >= first if leave == "maternity" else month == first
        state = run(month, *((event,) if inside else ()), opening=state).closing_state

    fourteenth = run(6, payroll=PayrollRun.fourteenth(2026, 6), opening=state)

    assert fourteenth.period_gross == Decimal("1764.02")


@pytest.mark.parametrize(
    ("shared_days", "item", "pay"),
    [(60, "_evt0_inps", "617.41"), (90, "_evt0_intg", "529.21")],
    ids=["paid-by-inps", "the-extra-month"],
)
def test_the_extra_month_of_the_mother(shared_days: int, item: str, pay: str) -> None:
    """After the nine months INPS pays (68.6008 x 30 x 30%): 1,764.02 x 30%.

    DECLARED READING: the first 30 days without an INPS indemnity are the
    extra month; the caller checks that the leave was taken without a break.
    """
    assert amount(run(4, _parental(shared_days)), item) == Decimal(pay)


@pytest.mark.parametrize(
    ("by_father", "pay", "noticed"),
    [(True, "617.41", False), (False, "529.21", False), (None, "529.21", True)],
    ids=["father", "mother", "unstated"],
)
def test_the_extra_month_of_the_father_is_at_the_statutory_indemnity(
    by_father: bool | None, pay: str, *, noticed: bool
) -> None:
    """P. 68: 30% of the INPS base, 68.6008 x 30 x 30% = 617.41.

    An unstated parent is paid as the mother, with a notice that blocks nothing.
    """
    result = run(4, _parental(90, by_father=by_father))

    assert amount(result, "_evt0_intg") == Decimal(pay)
    notices = [i.blocks for i in result.issues if i.code == "parental_parent_unknown"]
    assert notices == [False] * noticed


@pytest.mark.parametrize(
    ("by_father", "pay", "noticed"),
    [(True, "20.58", False), (False, "17.64", False), (None, "17.64", True)],
    ids=["father", "mother", "unstated"],
)
def test_the_extra_month_by_the_hour_uses_the_same_parent_rule(
    by_father: bool | None, pay: str, *, noticed: bool
) -> None:
    """Two half-days give one day: 30% of 68.6008 or of 1,764.02 / 30."""
    leave = HourlyParentalLeaveEvent(
        hours=tuple(LeaveHours(date(2026, 4, day), Decimal(4)) for day in (1, 2)),
        child_born_on=date(2025, 8, 1),
        taken=ParentalLeaveTaken(own_days=90, enhanced_days=90, shared_days=90),
        average_daily_hours=Decimal(8),
        topped_up_days_before=Decimal(0),
        local_hourly_agreement=False,
        taken_by_father=by_father,
    )
    result = run(4, leave)

    assert amount(result, "_evt0_intg") == Decimal(pay)
    notices = [i.blocks for i in result.issues if i.code == "parental_parent_unknown"]
    assert notices == [False] * noticed


@pytest.mark.parametrize(
    ("by_father", "pay"),
    [(True, "617.41"), (False, "529.21")],
    ids=["father", "mother"],
)
def test_the_extra_month_follows_the_paid_one_in_the_same_leave(
    by_father: bool, pay: str
) -> None:
    """April is the last month INPS pays: the 30 days of the clause start in May."""
    leave = _parental(60, ended_on=date(2026, 5, 30), by_father=by_father)

    assert amount(run(4, leave), "_evt0_inps") == Decimal("617.41")
    assert not items(run(4, leave), "_intg")
    assert amount(run(5, leave), "_evt0_intg") == Decimal(pay)


@pytest.mark.parametrize("leave", ["father", "violence"])
def test_ten_days_at_the_whole_pay(leave: str) -> None:
    """67.8469 x 10 = 678.47 on the employer, and the net of a worked month."""
    event = (
        PaternityLeaveEvent(_TEN, days_taken_before=10)
        if leave == "father"
        else GenderViolenceLeaveEvent(_TEN, days_taken_before=Decimal(90))
    )
    result = run(3, event)

    assert amount(result, "_evt0_own") == Decimal("678.47")
    assert result.period_net == run(3).period_net
