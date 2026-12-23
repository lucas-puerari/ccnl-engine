"""Autoscuole: exit in probation, banked overtime, promotion, by hand.

Signed CCNL of 28 February 2023, level 4 in 2026: 1057.07 + 442.41 + 10.33 =
1509.81 a month, over 22 a day (art. 13 c. 3), over 170 8.881235 an hour.

- Art. 5 c. 5 (p. 11): "la retribuzione fino alla metà o alla fine del mese in
  corso, a seconda che la risoluzione avvenga entro la prima o la seconda
  quindicina".  An end on 10 June 2026 pays the eleven weekdays to the 15th:
  528.54 + 221.21 + 5.17 = 754.92.  After the 15th the whole month, 1509.81,
  in February too, with its twenty weekdays.  An end on 10 June after the
  probation pays its eight weekdays: 384.39 + 160.88 + 3.76 = 549.03.
- Art. 16 cc. 14-15 (p. 19): the premium with the month of the work, the hours
  not taken at the end of the year.  Two hours at 15%: 8.881235 x 2 x 15% =
  2.66, and 17.76 in January.
- Art. 17 c. 5 (p. 19): "manterrà l'importo degli scatti di anzianità maturati
  nel livello di provenienza".  Three increments of level 3 on 1 February 2026:
  3 x 14.98 = 44.94, not 48.03.  Five increments of level 3, 74.90, are 4.68 of
  level 4: the next adds the rest to five, 5 x 16.01 = 80.05.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import LeaveBucket, OvertimeEvent, WorkEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from ccnl_engine.balance.models import PeriodState
    from ccnl_engine.period.results import PeriodResult


def _run(
    month: int,
    period: EmploymentPeriod,
    *events: WorkEvent,
    opening: PeriodState | None = None,
    promotion: SeniorityPromotion | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=period,
                seniority=replace(
                    SeniorityFact.since(
                        period.started_on, SenioritySource.EMPLOYER_RECORDS
                    ),
                    promotion=promotion,
                ),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
            opening_state=opening or fresh_tax_year(2026),
        )
    )


def _monthly(result: PeriodResult) -> Decimal:
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.startswith(("base_salary", "allowance"))
        ),
        Decimal(0),
    )


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("ended", "probation_until", "paid"),
    [
        (date(2026, 6, 10), date(2026, 8, 3), "754.92"),
        (date(2026, 6, 17), date(2026, 8, 3), "1509.81"),
        (date(2026, 2, 17), date(2026, 3, 31), "1509.81"),
        (date(2026, 6, 10), date(2026, 6, 5), "549.03"),
    ],
    ids=["first-half", "second-half", "february", "after-it"],
)
def test_an_exit_in_probation(ended: date, probation_until: date, paid: str) -> None:
    """To the 15th, to the end of the month, or the days employed."""
    period = EmploymentPeriod(date(2026, 1, 2), ended, probation_until=probation_until)
    result = _run(ended.month, period)
    assert _monthly(result) == Decimal(paid)
    assert "probation_exit_unknown" not in {i.code for i in result.issues}


def test_an_early_exit_asks_for_the_probation() -> None:
    """Without the probation the days employed are paid, with a notice."""
    result = _run(6, EmploymentPeriod(date(2026, 5, 4), date(2026, 6, 10)))
    assert _monthly(result) == Decimal("549.03")
    (notice,) = (i for i in result.issues if i.code == "probation_exit_unknown")
    assert notice.fact == "probation_until"


@pytest.mark.census("autoscuole-unasca")
def test_banked_hours_pay_the_premium_then_the_hours_left() -> None:
    """2.66 in June, two hours in the permits of the year, 17.76 in January."""
    employed = EmploymentPeriod(date(2025, 1, 2), None)
    banked = OvertimeEvent(date(2026, 6, 10), Decimal(2), banked=True)
    june = _run(6, employed, banked)
    (premium,) = (i for i in june.pay_items if "evt0" in i.item_id)
    assert premium.amount == Decimal("2.66")
    (before,) = (
        b
        for b in _run(6, employed).closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.EX_FESTIVITA
    )
    (after,) = (
        b
        for b in june.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.EX_FESTIVITA
    )
    assert after.accrued - before.accrued == Decimal(2)

    left = LeaveBalance(
        LeaveBucket.EX_FESTIVITA, 2025, Decimal(32 * 12 + 2 * 12), Decimal(32 * 12)
    )
    january = _run(1, employed, opening=fresh_tax_year(2026, leave_balances=(left,)))
    (paid,) = (i for i in january.pay_items if i.item_id.startswith("leave_"))
    assert paid.amount == Decimal("17.76")


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("hired", "promoted", "amount"),
    [
        (date(2020, 1, 2), date(2026, 2, 1), "44.94"),
        (date(2016, 1, 2), date(2026, 2, 1), "74.90"),
        (date(2014, 1, 2), date(2024, 6, 1), "80.05"),
    ],
    ids=["three", "five", "five-and-the-rest"],
)
def test_a_promotion_keeps_the_increments(
    hired: date, promoted: date, amount: str
) -> None:
    """The increments of level 3 of a worker of level 4, in March 2026."""
    result = _run(
        3, EmploymentPeriod(hired, None), promotion=SeniorityPromotion(promoted, "3")
    )
    (scatti,) = (i for i in result.pay_items if i.item_id.startswith("seniority"))
    assert scatti.amount == Decimal(amount)
