"""The average commissions in the institutes of a whole run.

The hand figures are those of the text test of the clauses.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    OvertimeEvent,
    OvertimeKind,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.commission.rules import (
    COMMISSION_AVERAGE,
    extra_month_commission,
    leave_commission,
    paid_absence_commission,
    with_commission,
)
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_commission_averages_text as text,
)
from tests.mutation.italian_payroll_engine.variable_pay.commission.window.test_rules import (  # noqa: E501
    _ALL,
    _COMMERCIO,
    _COOPERATIVE,
    _request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.run.models import PayrollRun

pytestmark = pytest.mark.census("commercio-confcommercio")

_DAY = date(2026, 3, 9)
_MARCH = date(2026, 3, 31)
_FERIE = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(1))
_PERMIT = LeaveTakenEvent(_DAY, LeaveBucket.ROL, Decimal(8))
_WEEK = SicknessEpisode("E1", date(2026, 2, 27), date(2026, 3, 4))
_INJURY = WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 9))
_VIOLENCE = GenderViolenceLeaveEvent(days=(_DAY, date(2026, 3, 10)))
_TWO = (_DAY, date(2026, 3, 10))
_MONTHS = MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30))


@pytest.mark.parametrize(
    ("run", "event", "field", "amount", "more"),
    [
        (text._MARCH, text._FERIE, "leave_amount", "150", "150"),
        (text._MARCH, text._PERMIT, "twelve_month_average", "800", "38.10"),
        (text._MARCH, text._OVERTIME, "half_year_average", "800", "54.76"),
        (text._MARCH, text._NIGHT, "half_year_average", "800", "5.71"),
        (text._NOVEMBER, None, "twelve_month_average", "800", "61.54"),
    ],
    ids=["ferie", "permit", "overtime", "night", "sunday-holiday"],
)
def test_an_institute_of_the_month(
    run: PayrollRun, event: WorkEvent | None, field: str, amount: str, more: str
) -> None:
    """The amount by hand over a zero average."""
    text.test_an_institute_of_the_month_holds_its_window(
        run, event, field, amount, more
    )


def test_the_institutes_of_the_termination() -> None:
    """The ratei of each window and the notice."""
    both = {"twelve_month_average": "800", "year_average": "600"}
    text.test_the_ratei_at_the_end_hold_the_averages("4", both, "150", "600")
    text.test_the_notice_holds_the_three_years_of_art_2121()


def test_the_extra_months_and_the_part_time_worker() -> None:
    """Each extra month on its window; 400 of a half-time worker are 800."""
    text.test_an_extra_month_holds_the_average_of_its_window(
        text._DECEMBER, "year_average", "2616.68"
    )
    text.test_an_extra_month_holds_the_average_of_its_window(
        text._JUNE, "twelve_month_average", "2581.68"
    )
    text.test_the_supplementary_hours_of_a_part_time_worker()


def test_the_minimum_does_not_pay_a_day_twice() -> None:
    """105% less the fixed part, the sales and the days on the average."""
    text.test_the_minimum_counts_the_commissions_of_the_days_off(
        (text._ILLNESS,), {"twelve_month_average": "400"}, "35.72"
    )
    text.test_the_minimum_counts_the_commissions_of_the_days_off(
        (text._FERIE,), {"leave_amount": "150"}, "70.33"
    )


def test_the_quadri_keep_the_normale_retribuzione() -> None:
    """Art. 149: 30% of the normale retribuzione on a Sunday, no commissions."""
    sunday = OvertimeEvent(date(2026, 3, 8), Decimal(10), kind=OvertimeKind.SUNDAY)
    paid, zero = (
        text._run(text._MARCH, sunday, level="Q", stated={"half_year_average": v})
        for v in ("800", "0")
    )
    assert paid.period_gross == zero.period_gross


def test_the_chain_takes_the_average_as_an_allowance() -> None:
    """A last allowance outside part time and apprenticeship; zero adds none."""
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())

    assert with_commission(chain, Decimal(0)) is chain
    ((allowance, amount),) = with_commission(chain, Decimal(800)).allowances
    assert amount == Decimal(800)
    assert allowance.code == COMMISSION_AVERAGE == "commission_average"
    assert allowance.description == "average commissions (istituti riflessi)"
    assert allowance.part_time_proportionable is False
    assert allowance.apprenticeship_pct_relevant is False
    (period,) = allowance.monthly.periods
    assert (period.valid_from, period.valid_until) == (date.min, None)
    assert period.value == Decimal(800)


def test_a_regular_run_holds_no_whole_average() -> None:
    """Only the two extra months do."""
    amounts = [
        extra_month_commission(_COMMERCIO, _request("4", _ALL), kind)
        for kind in ("thirteenth", "fourteenth", "regular")
    ]
    assert amounts == [Decimal(2), Decimal(1), Decimal(0)]


@pytest.mark.parametrize(
    ("level", "events", "off", "absence"),
    [
        ("4", (_FERIE, _PERMIT), "187.14", "187.14"),
        ("OV1", (_FERIE, _PERMIT), "67.14", "67.14"),
        ("4", (_MONTHS,), "0", "780"),
        ("4", (_PERMIT, _MONTHS), "37.14", "817.14"),
        ("4", (_WEEK, _INJURY), "0", "210"),
        ("4", (_VIOLENCE,), "0", "60"),
        ("4", (PaternityLeaveEvent(_TWO),), "0", "60"),
        ("4", (AbsenceEvent(date(2026, 3, 2), Decimal(40)),), "0", "0"),
    ],
    ids=[
        "ferie-and-permit",
        "OV1",
        "whole-month",
        "both",
        "injury",
        "violence",
        "paternity",
        "unpaid",
    ],
)
def test_the_commissions_of_the_days_off(
    level: str, events: tuple[object, ...], off: str, absence: str
) -> None:
    """780: 30 a day, 37.14 for 8 hours of 168; the ferie of level 4 are 150.

    An illness to 4 March and an injury from the 4th to the 9th: the 2nd to
    the 9th without Sunday the 8th, seven days, 210.
    """
    facts = CommissionFacts(
        twelve_month_average=Decimal(780), leave_amount=Decimal(150)
    )
    request = _request(level, facts, events)
    request.weekly_hours = request.full_time_weekly_hours = None  # type: ignore[misc]

    assert leave_commission(_COMMERCIO, request, _MARCH) == Decimal(off)
    assert paid_absence_commission(_COMMERCIO, request, _MARCH) == Decimal(absence)


def test_the_days_left_out_do_not_count() -> None:
    """Seven days of 30, one of them paid without commissions."""
    facts = CommissionFacts(twelve_month_average=Decimal(780))
    request = _request(
        "4", facts, (SicknessEpisode("E", date(2026, 3, 2), date(2026, 3, 9)),)
    )
    request.weekly_hours = request.full_time_weekly_hours = None  # type: ignore[misc]
    left_out = frozenset({date(2026, 3, 9), date(2026, 3, 30)})

    assert paid_absence_commission(_COMMERCIO, request, _MARCH) == Decimal(210)
    assert paid_absence_commission(_COMMERCIO, request, _MARCH, left_out) == 180


def test_a_worker_without_commissions_holds_none() -> None:
    """The CCNL without the clause pays nothing for a day off."""
    request = _request(
        "2", CommissionFacts(twelve_month_average=Decimal(780)), (_FERIE, _MONTHS)
    )
    assert leave_commission(_COOPERATIVE, request, _MARCH) == 0
    assert paid_absence_commission(_COOPERATIVE, request, _MARCH) == 0
