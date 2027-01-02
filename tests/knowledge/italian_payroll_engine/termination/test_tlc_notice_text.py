"""TLC Asstel, art. 50 of the coordinated text of 29 October 2026 (PDF p. 116).

Two tables, for either party, up to 5 years, over 5 and up to 10, over 10:

- until 30 June 2026: levels 1-4 1, 1 and a half, 2 months; level 5 1 and a
  half, 2, 2 and a half; levels 6-7 2, 3, 4;
- from 1 July 2026: areas A and B 1, 1 and a half, 2; C and D 2, 3, 4.

The table of confluence (p. 203) puts 1-2 in A1-A2, 3-4 in B1-B2, 5 and 5S
in C1-C2, 6-7 in C3-C4, Q in D1.  By hand, C1 hired on 2 February 2025:
1988.73 x 13 / 12 = 2154.4575 a month; an act of 30 June 2026 owes one
month and a half, 3231.69, from 1 July to 15 August; one of 1 July two
months, 4308.92, from 16 July to 15 September.

Art. 20 c. 8 (p. 32): fifteen days at the end of an apprenticeship.  Art. 15
c. 3 (p. 24): none in probation.  Art. 50 c. 1: none for just cause.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent, TfrAdvanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    events_pay,
    run_tlc,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    length,
    terminate,
)

_ID = "telecomunicazioni-asstel"
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_LOW = ((1, 0), (1, 15), (2, 0))
_FIFTH = ((1, 15), (2, 0), (2, 15))
_HIGH = ((2, 0), (3, 0), (4, 0))
_WORKER = Leaver(_ID, "C1", date(2025, 2, 2))


def _row(
    level: str, cause: TerminationCause, received_on: date
) -> tuple[tuple[int, int] | None, ...]:
    return tuple(
        length(_ID, level, m, cause=cause, received_on=received_on)
        for m in (60, 120, 121)
    )


@pytest.mark.census("telecomunicazioni-asstel")
@_BOTH
@pytest.mark.parametrize("day", [date(2026, 6, 30), date(2026, 7, 1)], ids=str)
def test_areas_a_and_b_keep_their_terms(cause: TerminationCause, day: date) -> None:
    """Levels 1 to 4 before July and areas A and B after it."""
    assert {lv: _row(lv, cause, day) for lv in ("A1", "A2", "B1", "B2")} == (
        dict.fromkeys(("A1", "A2", "B1", "B2"), _LOW)
    )


@pytest.mark.census("telecomunicazioni-asstel")
@_BOTH
def test_areas_c_and_d_change_only_for_the_fifth_level(
    cause: TerminationCause,
) -> None:
    """C1 and C2, the old level 5, pass from the middle to the high column."""
    before, after = date(2026, 6, 30), date(2026, 7, 1)
    levels = ("C1", "C2", "C3", "C4", "D1")

    assert {lv: _row(lv, cause, before) for lv in levels} == {
        "C1": _FIFTH,
        "C2": _FIFTH,
        "C3": _HIGH,
        "C4": _HIGH,
        "D1": _HIGH,
    }
    assert {lv: _row(lv, cause, after) for lv in levels} == dict.fromkeys(levels, _HIGH)


@pytest.mark.census("telecomunicazioni-asstel")
@pytest.mark.parametrize(
    ("act", "amount", "first", "last"),
    [
        (date(2026, 6, 30), "3231.69", "2026-07-01", "2026-08-15"),
        (date(2026, 7, 1), "4308.92", "2026-07-16", "2026-09-15"),
    ],
    ids=["june", "july"],
)
def test_the_indemnity_in_lieu(act: date, amount: str, first: str, last: str) -> None:
    """Art. 50 c. 4: the pay of the notice not given."""
    due = decision(terminate(_WORKER, act), "notice_indemnity_due")

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == first
    assert due.inputs["notice_last_day"] == last


@pytest.mark.census("telecomunicazioni-asstel")
def test_the_worker_who_resigns_owes_the_same() -> None:
    """Art. 50 c. 4: "deve corrispondere all'altra un'indennità"."""
    owed = decision(
        terminate(_WORKER, date(2026, 6, 30), _R), "notice_withheld_from_worker"
    )

    assert owed.amount == Decimal("3231.69")


@pytest.mark.census("telecomunicazioni-asstel")
def test_the_end_of_an_apprenticeship_takes_fifteen_days() -> None:
    """Art. 20 c. 8 p. 32: apprentice terms continue for 15 days of notice.

    Fifteen days from the end of the training, 1 to 15 April.

    By hand: an apprentice for C1 is paid as B2 in the second half, 1841.94,
    with one increment of 24.38: 1866.32 x 13 / 12 = 2021.8467, half of it.
    """
    end = date(2026, 3, 31)
    worker = Leaver(_ID, "C1", date(2023, 4, 1), contract=apprentice_until(end))

    due = decision(
        terminate(worker, date(2026, 3, 10), ended=end), "notice_indemnity_due"
    )

    assert due.amount == Decimal("1010.92")
    assert due.inputs["unworked_days"] == "15"
    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_last_day"] == "2026-04-15"


@pytest.mark.census("telecomunicazioni-asstel")
@pytest.mark.parametrize(("cause", "amount"), [(_D, "4308.92"), (_R, "0.00")])
def test_notice_after_the_certified_protection_period(
    cause: TerminationCause, amount: str
) -> None:
    """Arts. 36 c. 14 p. 96 and 37 c. 5 p. 98: pay on dismissal, not injury exit.

    The employer states expiry of protection and dismissal with no worked
    notice: July C1 owes 2 x EUR 1988.73 x 13 / 12 = EUR 4308.92. The
    worker's injury withdrawal does not post a notice payment or deduction.
    """
    day = date(2026, 7, 31)
    period = EmploymentPeriod(_WORKER.hired_on, day, cause, just_cause=False)
    events = (NoticeIndemnityEvent(day),) if cause is _D else ()
    result = run_tlc(7, period=period, events=events)
    if cause is _D:
        assert decision(result, "notice_indemnity_due").amount == Decimal(amount)
    else:
        assert not any("notice" in item.item_id for item in result.pay_items)


@pytest.mark.census("telecomunicazioni-asstel")
def test_precautionary_dismissal_uses_the_stated_effective_date() -> None:
    """Art. 49 c. 2 p. 115: dismissal takes effect at the start of the hold.

    A hold starts on 31 March; dismissal is notified in April, so 30 March
    is the last paid day. Pay 25/26 x EUR 1988.73 = EUR 1912.24.
    """
    period = EmploymentPeriod(
        date(2025, 1, 1),
        date(2026, 3, 30),
        _D,
        just_cause=True,
    )
    result = run_tlc(period=period)
    assert sum(
        map(Decimal, cents(result, "base_salary", "allowance_ERS_SETTORE").values())
    ) == Decimal("1912.24")


@pytest.mark.census("telecomunicazioni-asstel")
def test_the_violence_leave_advance_can_be_stated_before_eight_years() -> None:
    """Art. 32 c. 18 p. 90: advance at most 70% of the approved TFR base.

    Caller certifies EUR 1000 available after one year; 70% is EUR 700.
    The engine pays the stated gross and records it as an advance, not salary.
    """
    event = TfrAdvanceEvent(date(2026, 3, 5), Decimal(700))
    result = run_tlc(events=(event,))
    assert events_pay(result) == ["700"]
    (quota,) = result.closing_state.accrual.tfr_quotas
    assert [advance.amount for advance in quota.advances] == [Decimal(700)]


@pytest.mark.census("telecomunicazioni-asstel")
@pytest.mark.parametrize(("until", "expected"), [(30, "165.72"), (31, "0.00")])
def test_confirmed_probation_counts_in_the_thirteenth(
    until: int, expected: str
) -> None:
    """Art. 42 cc. 3-4 p. 106: confirmed probation counts from hire.

    The C1 twelfth rounds by element: EUR 1948.73 / 12 gives EUR 162.39
    and EUR 40 / 12 gives EUR 3.33, total EUR 165.72. A part-year exit still
    in probation has no contractual twelfth under the 'non in prova' clause.
    """
    period = EmploymentPeriod(
        date(2026, 3, 1),
        date(2026, 3, 31),
        _D,
        just_cause=False,
        probation_until=date(2026, 3, until),
    )
    result = run_tlc(period=period)
    assert cents(result, "extra_month_thirteenth") == {
        "extra_month_thirteenth": expected
    }


@pytest.mark.census("telecomunicazioni-asstel")
def test_a_dismissal_for_just_cause_owes_none() -> None:
    """Art. 50 c. 1: "Fatta eccezione per i licenziamenti per giusta causa"."""
    result = terminate(_WORKER, date(2026, 3, 10), just_cause=True)

    assert decision(result, "notice_not_owed").amount == 0
    assert not [i for i in result.pay_items if "notice" in i.item_id]


@pytest.mark.census("telecomunicazioni-asstel")
@_BOTH
def test_the_probation_owes_none(cause: TerminationCause) -> None:
    """Art. 15 c. 3: either party, at any time, without notice or indemnity."""
    result = terminate(
        Leaver(_ID, "C1", date(2026, 2, 1)),
        date(2026, 3, 10),
        cause,
        probation_until=date(2026, 7, 31),
    )

    assert decision(result, "notice_not_owed_in_probation").amount == 0
    assert not [i for i in result.pay_items if "notice" in i.item_id]
