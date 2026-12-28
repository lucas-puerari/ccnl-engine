"""Commercio: the average commissions read from the months already closed.

2026 text (PDF pages).  Art. 224 (p. 232): "media delle provvigioni o delle
percentuali maturate nell'anno corrente o comunque nel periodo di minore
servizio"; art. 225 (p. 233): "percepiti nei dodici mesi precedenti la
maturazione del diritto"; art. 152 (pp. 181-182): "media dell'ultimo semestre
solare".

By hand, hired on 12 January 2026, whole months from February.  Sales from
February to June: 600, 800, 1,000, 900 and 700.

- Quattordicesima paid before June closes: 3,300 / 4 = 825.  After: 4,000 / 5 =
  800.
- Overtime in July reads January to June: 800.  In May the last half-year ended
  before the hire: nothing to average.
- Tredicesima, with 500 from July to November: (4,000 + 2,500) / 10 = 650.
- 8 hours of permit in March pay 600 x 8 / 168 = 28.57 beside the 800 of
  sales: 828.57 perceived.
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
from ccnl_engine.balance.competence.month.models import ClosedMonth
from ccnl_engine.event.facade import BonusEvent
from ccnl_engine.events import LeaveTakenEvent, OvertimeEvent, SicknessEpisode
from ccnl_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult
    from ccnl_engine.balance.models import PeriodState
    from ccnl_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("commercio-confcommercio")

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2026, 1, 12)
_SALES = {1: 300, 2: 600, 3: 800, 4: 1000, 5: 900, 6: 700} | dict.fromkeys(
    range(7, 13), 500
)
_CODE = "averaged_on_closed_months"
_PERMIT = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.ROL, Decimal(8))


def _run(
    run: PayrollRun,
    opening: PeriodState,
    *events: WorkEvent,
    hired: date | None = _HIRED,
    on_commission: bool = True,
    twelve_month_average: Decimal | None = None,
) -> PeriodResult:
    paid = CommissionFacts(
        fixed_part=Decimal(1500), twelve_month_average=twelve_month_average
    )
    facts = PeriodFacts(events=events, commission=paid if on_commission else None)
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=None if hired is None else EmploymentPeriod(hired),
                seniority=SeniorityFact.since(
                    hired or date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(20), patron_saint_day="06-24"),
            facts=facts,
            opening_state=opening,
        )
    )


def _month(
    month: int,
    opening: PeriodState,
    *events: WorkEvent,
    twelve_month_average: Decimal | None = None,
) -> PeriodResult:
    sales = BonusEvent(date(2026, month, 25), Decimal(_SALES[month]), kind="commission")
    return _run(
        PayrollRun.regular(2026, month),
        opening,
        sales,
        *events,
        twelve_month_average=twelve_month_average,
    )


def _closed(last: int, first: int = 1) -> PeriodState:
    state = fresh_tax_year()
    for month in range(first, last + 1):
        state = _month(month, state).closing_state
    return state


def _averages(result: PeriodResult) -> dict[str, tuple[Decimal | None, str, str]]:
    return {
        str(d.inputs["average"]): (
            d.amount,
            str(d.inputs["first_month"]),
            str(d.inputs["last_month"]),
        )
        for d in result.decisions
        if d.reason_code == _CODE
    }


def _unknown(result: PeriodResult) -> list[str]:
    return [
        i.message
        for i in result.issues
        if i.code.startswith("commission_") and i.code.endswith("_unknown")
    ]


@pytest.mark.parametrize(
    ("last", "average", "until"), [(5, "825.00", "2026-05"), (6, "800.00", "2026-06")]
)
def test_the_quattordicesima_reads_the_twelve_months_before(
    last: int, average: str, until: str
) -> None:
    """The month of the hire is not whole: neither its sales nor its month count."""
    june, opening = PayrollRun.fourteenth(2026, 6), _closed(last)
    result = _run(june, opening)

    amount = Decimal(average)
    assert _averages(result) == {"twelve_month_average": (amount, "2026-02", until)}
    assert not _unknown(result)
    same = _run(june, opening, twelve_month_average=amount)
    assert same.period_gross == result.period_gross
    assert _averages(same) == {}
    none = _run(june, opening, twelve_month_average=Decimal(0))
    assert result.period_gross > none.period_gross


def test_the_tredicesima_reads_the_months_of_the_year() -> None:
    """(4,000 + 5 x 500) / 10 = 650, December not closed yet."""
    result = _run(PayrollRun.thirteenth(2026, 12), _closed(11))
    assert _averages(result) == {
        "year_average": (Decimal("650.00"), "2026-02", "2026-11")
    }


def test_the_overtime_reads_the_last_calendar_half_year() -> None:
    """In July 800; in May the half-year ended before the hire."""
    july = _month(7, _closed(6), OvertimeEvent(date(2026, 7, 8), Decimal(10)))
    assert _averages(july) == {
        "half_year_average": (Decimal("800.00"), "2026-02", "2026-06")
    }
    may = _month(5, _closed(4), OvertimeEvent(date(2026, 5, 8), Decimal(10)))
    (message,) = _unknown(may)
    assert "half_year_average" in message
    assert "not closed here" not in message


def test_the_averages_paid_for_the_days_off_are_perceived_too() -> None:
    """800 + 600 x 8 / 168 = 828.57."""
    march = _month(3, _closed(2), _PERMIT)
    assert not _unknown(march)
    assert march.closing_state.accrual.closed_months[-1].commissions == Decimal(
        "828.57"
    )


def test_a_month_not_closed_here_is_named() -> None:
    """Closed from March on: February is asked for, nothing is averaged."""
    result = _run(PayrollRun.fourteenth(2026, 6), _closed(5, first=3))
    (message,) = _unknown(result)
    assert message.endswith("(months not closed here: 2026-02)")
    assert _averages(result) == {}
    assert not result.is_payable


def test_a_month_with_an_unknown_average_is_unknown() -> None:
    """The permit of a March opened with no history leaves its month open."""
    march = _month(3, fresh_tax_year(), _PERMIT)
    (kept,) = march.closing_state.accrual.closed_months
    assert kept.commissions is None


def test_an_adjustment_adds_its_commissions_to_the_month() -> None:
    """150 more for April: 1,150; March, unknown or not, stays."""
    april = _month(4, _closed(3)).closing_state
    more = BonusEvent(date(2026, 4, 28), Decimal(150), kind="commission")
    after = _run(PayrollRun.adjustment(2026, 4), april, more).closing_state
    months = [m.commissions for m in after.accrual.closed_months]
    assert months == [Decimal(300), Decimal(600), Decimal(800), Decimal(1150)]


def _with(past: list[date]) -> PeriodState:
    state = fresh_tax_year()
    months = tuple(ClosedMonth(m, commissions=Decimal(100)) for m in past)
    accrual = replace(state.accrual, closed_months=months)
    return replace(state, accrual=accrual)


def test_twelve_closed_months_need_no_day_of_hire() -> None:
    """June 2025 to May 2026 at 100; without June 2025 nothing is averaged."""
    past = [date(2025, m, 1) for m in range(6, 13)]
    past += [date(2026, m, 1) for m in range(1, 6)]
    june = PayrollRun.fourteenth(2026, 6)
    whole = _run(june, _with(past), hired=None)
    assert _averages(whole) == {
        "twelve_month_average": (Decimal("100.00"), "2025-06", "2026-05")
    }
    (message,) = _unknown(_run(june, _with(past[1:]), hired=None))
    assert message.endswith("(months not closed here: 2025-06)")


def test_the_state_keeps_twelve_months() -> None:
    """From February 2025 to January 2026, then February 2026: the first goes."""
    past = [date(2025, m, 1) for m in range(2, 13)] + [date(2026, 1, 1)]
    after = _month(2, _with(past)).closing_state
    kept = [(m.month, m.commissions) for m in after.accrual.closed_months]
    assert kept == [
        *((m, Decimal(100)) for m in past[1:]),
        (date(2026, 2, 1), Decimal(600)),
    ]


def test_the_tfr_of_a_sickness_holds_the_average_too() -> None:
    """Sick in April on the average of February and March, 700: none is asked."""
    ill = SicknessEpisode("E1", date(2026, 4, 7), date(2026, 4, 11))
    april = _month(4, _closed(3), ill)
    assert _averages(april)["twelve_month_average"][0] == Decimal("700.00")
    assert not _unknown(april)
    same = _month(4, _closed(3), ill, twelve_month_average=Decimal(700))
    assert (
        same.closing_state.accrual.tfr_quotas == april.closing_state.accrual.tfr_quotas
    )


def test_a_worker_not_paid_by_commission_keeps_none() -> None:
    """No object and no sales: the state holds no month."""
    run = PayrollRun.regular(2026, 2)
    result = _run(run, fresh_tax_year(), on_commission=False)
    assert result.closing_state.accrual.closed_months == ()
