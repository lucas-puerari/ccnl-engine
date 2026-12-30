"""The diaria average through a whole run of an operatore di vendita.

An average of 1,000 a month: 500 is pay (protocol art. 11).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import LeaveTakenEvent, NoticeIndemnityEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.variable_pay.test_commercio_agreed_diaria_text import (  # noqa: E501
    _MARCH,
    _paid,
    _run,
)

pytestmark = pytest.mark.census("commercio-confcommercio")

_AVERAGE = Decimal(1000)
_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(3))
_NOTICE = "agreed_diaria_average_unknown"


@pytest.mark.parametrize(
    "run",
    [PayrollRun.thirteenth(2026, 12), PayrollRun.fourteenth(2026, 6)],
    ids=["tredicesima", "quattordicesima"],
)
def test_an_extra_month_pays_half(run: PayrollRun) -> None:
    """500 more, and the notice only when the average is not stated."""
    stated, none, unstated = (
        _run(run, average=average) for average in (_AVERAGE, Decimal(0), None)
    )

    assert stated.period_gross - none.period_gross == Decimal(500)
    assert unstated.period_gross == none.period_gross
    assert _NOTICE in {i.code for i in unstated.issues}
    assert _NOTICE not in {i.code for i in stated.issues}


def test_the_ferie_pay_a_26th_a_day() -> None:
    """Three days: 3 x 500 / 26 = 57.69."""
    stated = _run(_MARCH, _FERIE, average=_AVERAGE)

    assert stated.period_gross - _run(_MARCH, _FERIE).period_gross == Decimal("57.69")


def test_the_closing_run_pays_the_ratei_and_the_indemnities() -> None:
    """Ratei 250 more, residual leave on 500 more, notice 2,586.55."""
    period = EmploymentPeriod(
        date(2026, 1, 1),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        just_cause=False,
    )
    act = NoticeIndemnityEvent(date(2026, 3, 31))
    stated = _run(_MARCH, act, average=_AVERAGE, period=period)
    none = _run(_MARCH, act, average=Decimal(0), period=period)

    (leave,) = (
        d.inputs["monthly_pay"]
        for d in stated.decisions
        if d.capability == "termination_residual_leave"
    )
    assert leave == Decimal("2217.04")
    assert _paid(stated, "extra_month_earning") - _paid(
        none, "extra_month_earning"
    ) == Decimal(250)
    assert _paid(stated, "notice_indemnity_item") == Decimal("2586.55")
