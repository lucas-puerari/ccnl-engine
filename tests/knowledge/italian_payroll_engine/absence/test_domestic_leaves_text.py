"""The leaves of a domestic worker the family pays nothing for.

CCNL lavoro domestico of 28 October 2025, arts. 21, 25, 29 and 39.  INPS pays
the maternity, paternity and gender-violence indemnity itself (D.L. 663/1979
art. 1 c. 6), and the leave of art. 25 c. 7 is unpaid.  Level BS in 2026, a
month: 1053.39 live-in, 737.39 live-in of art. 14 c. 2, 1291.33 non
convivente; a day of leave is a thirtieth.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_FIRST, _LAST = date(2026, 3, 1), date(2026, 3, 31)
_ZERO = Decimal(0)
_TEN_DAYS = tuple(date(2026, 3, day) for day in (9, 10, 11, 12, 13, 16, 17, 18, 19, 20))


def _run(
    ccnl_id: str,
    *events: WorkEvent,
    months: int | None = 0,
    as_of: date = _FIRST,
) -> PeriodResult:
    return domestic_month(
        ccnl_id,
        "BS",
        3,
        *events,
        period=EmploymentPeriod(date(2025, 1, 1)),
        seniority=(
            None
            if months is None
            else SeniorityFact(months, as_of, SenioritySource.PAYSLIP)
        ),
        roles=frozenset(),
        paid_hours=_ZERO,
    )


def _pay(result: PeriodResult) -> dict[str, Decimal]:
    """Return the pay items of the run by kind.

    Returns:
        The amount of each kind, contributions apart.
    """
    return {
        i.kind: i.amount
        for i in result.pay_items
        if i.kind not in {"employee_withholding_item", "employer_contribution_item"}
    }


def _matured(result: PeriodResult) -> Decimal:
    (window,) = result.closing_state.accrual.extra_month_windows
    return window.matured


def _ferie(result: PeriodResult) -> Decimal:
    return sum(
        (b.accrued for b in result.closing_state.accrual.leave.balances),
        _ZERO,
    )


@pytest.mark.parametrize(
    ("ccnl_id", "monthly", "tfr"),
    [
        (_LIVE_IN, "1053.39", "92.83"),
        (_REDUCED, "737.39", "69.42"),
        (_HOURLY, "1291.33", "95.65"),
    ],
)
def test_a_month_of_maternity_is_paid_by_inps(
    ccnl_id: str, monthly: str, tfr: str
) -> None:
    """Art. 25 c. 2: the month is deducted whole, and still accrues.

    March of leave: no pay and no indemnity on the payslip; the TFR quota is
    that of a month worked, (1053.39 + 199.80) / 13.5 = 92.83, three twelfths
    of the tredicesima are matured by the end of March, as without the leave.
    """
    worked = _run(ccnl_id)
    result = _run(ccnl_id, MaternityLeaveEvent(_FIRST, _LAST))

    assert _pay(result) == {
        "base_salary_earning": Decimal(monthly),
        "absence_deduction": Decimal(monthly),
        "tfr_accrual_item": Decimal(tfr),
    }
    assert result.period_net == _ZERO
    assert _pay(worked)["tfr_accrual_item"] == Decimal(tfr)
    assert _matured(result) == _matured(worked) == Decimal(3)
    assert _ferie(result) == _ferie(worked) > _ZERO
    (decision,) = (d for d in result.decisions if d.capability == "maternity_leave")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.amount == _ZERO
    assert "maternity_base_pay_unknown" not in {i.code for i in result.issues}
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("ccnl_id", "level", "whole"),
    [
        (_LIVE_IN, "CS", "1393.64"),
        (_REDUCED, "BS", "937.19"),
        (_HOURLY, "BS", "1291.33"),
    ],
)
def test_five_months_of_maternity_leave_the_tredicesima_whole(
    ccnl_id: str, level: str, whole: str
) -> None:
    """Art. 39 c. 3: it accrues in maternity, and no part is taken off.

    On leave from March to July 2026: 1193.84 + 199.80 = 1393.64, 737.39 +
    199.80 = 937.19 and 7.45 x 40 x 52 / 12 = 1291.33, as without the leave.
    By the other reading INPS pays part of the five ratei: the 580.68 of the
    first would be 134.28.
    """
    state = None
    for month in range(1, 13):
        away = 3 <= month <= 7
        last = date(2026, month, monthrange(2026, month)[1])
        state = domestic_month(
            ccnl_id,
            level,
            month,
            *([MaternityLeaveEvent(date(2026, month, 1), last)] if away else []),
            roles=frozenset(),
            paid_hours=_ZERO if away else None,
            opening=state,
        ).closing_state
    extra = domestic_month(
        ccnl_id,
        level,
        12,
        roles=frozenset(),
        opening=state,
        run=PayrollRun.thirteenth(2026, 12),
    )

    assert extra.period_gross == Decimal(whole)


@pytest.mark.parametrize(
    ("ccnl_id", "deduction", "tfr"),
    [
        (_LIVE_IN, "351.13", "92.83"),
        (_REDUCED, "245.80", "69.42"),
        (_HOURLY, "430.44", "95.65"),
    ],
)
def test_the_ten_days_of_the_father_are_paid_by_inps(
    ccnl_id: str, deduction: str, tfr: str
) -> None:
    """Art. 25 c. 3: ten working days, 1053.39 x 10 / 30 = 351.13 deducted."""
    result = _run(ccnl_id, PaternityLeaveEvent(_TEN_DAYS))
    pay = _pay(result)

    assert pay["absence_deduction"] == Decimal(deduction)
    assert pay["tfr_accrual_item"] == Decimal(tfr)
    assert "maternity_item" not in pay
    assert _matured(result) == Decimal(3)
    assert _ferie(result) == _ferie(_run(ccnl_id))
    (decision,) = (d for d in result.decisions if d.capability == "paternity_leave")
    assert decision.inputs["indemnity_advanced"] == "no"


@pytest.mark.parametrize(
    ("ccnl_id", "deduction", "tfr"),
    [
        (_LIVE_IN, "70.23", "92.83"),
        (_REDUCED, "49.16", "69.42"),
        (_HOURLY, "86.09", "95.65"),
    ],
)
def test_the_gender_violence_leave_is_paid_by_inps(
    ccnl_id: str, deduction: str, tfr: str
) -> None:
    """Art. 21 cc. 3-4: two days, 1053.39 x 2 / 30 = 70.23, and the accruals.

    "L'indennità è corrisposta direttamente dall'Inps"; the leave counts for
    the ferie, the tredicesima and the TFR.
    """
    result = _run(ccnl_id, GenderViolenceLeaveEvent(days=_TEN_DAYS[:2]))
    pay = _pay(result)

    assert pay["absence_deduction"] == Decimal(deduction)
    assert pay["tfr_accrual_item"] == Decimal(tfr)
    assert "maternity_item" not in pay
    assert _matured(result) == Decimal(3)
    assert _ferie(result) == _ferie(_run(ccnl_id))


@pytest.mark.parametrize(
    ("ccnl_id", "monthly", "deduction", "tfr"),
    [
        (_LIVE_IN, "1053.39", "702.26", "30.94"),
        (_REDUCED, "737.39", "491.59", "23.14"),
        (_HOURLY, "1291.33", "860.89", "31.88"),
    ],
)
def test_the_four_months_after_the_maternity_are_unpaid(
    ccnl_id: str, monthly: str, deduction: str, tfr: str
) -> None:
    """Art. 25 c. 7: "senza maturazione di alcun istituto retributivo".

    A whole month pays and accrues nothing, board and lodging included.  From
    11 to 31 March, 20 thirtieths: 1053.39 x 20 / 30 = 702.26 deducted, the TFR
    of the other ten, 1253.19 x 10 / 30 / 13.5 = 30.94, and no twelfth of the
    tredicesima, for ten days worked.
    """
    child, taken = date(2025, 12, 1), ParentalLeaveTaken(0, 0, 0)
    whole = _run(ccnl_id, ParentalLeaveEvent(_FIRST, _LAST, child, taken))
    part = _run(ccnl_id, ParentalLeaveEvent(date(2026, 3, 11), _LAST, child, taken))

    assert _pay(whole)["absence_deduction"] == Decimal(monthly)
    assert _pay(whole)["tfr_accrual_item"] == _ZERO
    assert "maternity_item" not in _pay(whole)
    assert _pay(part)["absence_deduction"] == Decimal(deduction)
    assert _pay(part)["tfr_accrual_item"] == Decimal(tfr)
    assert _matured(whole) == _matured(part) == Decimal(2)
    assert _ferie(whole) == _ZERO
    (decision,) = (d for d in whole.decisions if d.capability == "parental_leave")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert not {i.code for i in whole.issues} & {
        "parental_base_pay_unknown",
        "insured_absence_ccnl_not_modelled",
    }


@pytest.mark.parametrize(
    ("ccnl_id", "months", "injury_on", "matured"),
    [
        (ccnl_id, months, injury_on, matured)
        for ccnl_id in (_LIVE_IN, _REDUCED, _HOURLY)
        for months, injury_on, matured in (
            (5, "2026-03-05", 2),
            (5, "2026-03-06", 3),
            (6, "2026-03-01", 3),
            (6, "2026-01-01", 1),
            (23, "2026-01-02", 2),
            (24, "2026-01-01", 3),
        )
    ],
)
def test_the_tredicesima_of_an_injury_stops_with_the_post(
    ccnl_id: str, months: int, injury_on: str, matured: int
) -> None:
    """Art. 39 c. 3 and art. 29 c. 1: 10, 45 and 180 days by seniority.

    The injury goes on to 31 March; a month counts with 15 days (chiarimento
    a verbale 4).  Below six months of seniority on the injury day ten days
    accrue: from the 5th, four days worked and ten of injury make 14, from the
    6th they make 15.  From six months 45 days: from 1 January to 14 February,
    a day short of February; from the 2nd to the 15th.  From two years, 180.
    """
    day = date.fromisoformat(injury_on)
    result = _run(ccnl_id, WorkInjuryEvent(day, _LAST), months=months, as_of=day)

    assert _matured(result) == Decimal(matured)


def test_an_unknown_seniority_cuts_no_month() -> None:
    """The run asks for the seniority and stops the tredicesima on no guess."""
    result = _run(_LIVE_IN, WorkInjuryEvent(_FIRST, _LAST), months=None)

    assert _matured(result) == Decimal(3)
    assert "seniority_unknown" in {i.code for i in result.issues}
