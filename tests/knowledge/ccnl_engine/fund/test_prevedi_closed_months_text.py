"""Prevedi of an operaio hired from 1 October 2025, on the months already closed.

Accord of 4 July 2025, point 2: the fourth month pays "anche quello relativo ai
primi tre mesi"; CNCE vademecum: "con esclusivo riferimento [...] alle ore
ordinarie effettivamente lavorate", each month "arrotondato all'euro".

ANCE operaio of level 2 (0.0801 an hour), hired on 1 February 2026, 160, 150
and 168 hours from February to April and 152 in May:
12.82, 12.02, 13.46, 12.18 give 13 + 12 + 13 + 12 = 50.  Ended on 31 March,
two months: 0.060876 x (160 + 150) = 18.87, 19.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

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
from ccnl_engine.balance.persistence.serializers import (
    stored_state_from_json,
    stored_state_to_json,
)
from ccnl_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from ccnl_engine.interchange.state.services import stored_closing_state
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult
    from ccnl_engine.balance.models import PeriodState

pytestmark = pytest.mark.census("edilizia-ance")

_HIRED = date(2026, 2, 1)
_HOURS = {2: "160", 3: "150", 4: "168", 5: "152"}
_UNKNOWN = "contractual_fund_earlier_hours_unknown"


def _run(month: int, opening: PeriodState, **change: Any) -> PeriodResult:  # noqa: ANN401
    """Return the run of ``month`` opened with ``opening``.

    Returns:
        The regular run of an operaio of level 2, unless ``change`` says so.
    """
    hours = change.get("hours", _HOURS[month])
    earlier = change.get("earlier")
    hired = change.get("hired", _HIRED)
    run = change.get("run", PayrollRun.regular(2026, month))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, month, 20),
            employment=Employment(
                ccnl_id=change.get("ccnl", "edilizia-ance"),
                level_code="2",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, change.get("ended")),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                paid_into_fund_before=change.get("before", False),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=None
                if hours is None
                else ContributableHours(Decimal(hours)),
                earlier_ordinary_hours=earlier,
            ),
            opening_state=opening,
        )
    )


def _chain(months: range, **change: Any) -> PeriodState:  # noqa: ANN401
    """Return the state after the runs of ``months``, each opened by the last.

    Returns:
        The closing state; ``unstated`` is the month run without its hours.
    """
    state = fresh_tax_year()
    unstated = change.pop("unstated", None)
    for month in months:
        own = {"hours": None} if month == unstated else {}
        state = _run(month, state, **change, **own).closing_state
    return state


def _contribution(result: PeriodResult) -> Decimal:
    entries = result.ledger_entries
    account = "pension_fund_employer"
    return sum((e.amount for e in entries if e.account == account), Decimal(0))


def _unknown(result: PeriodResult) -> list[str]:
    return [i.message for i in result.issues if i.code == _UNKNOWN]


def test_the_fourth_month_reads_the_hours_of_the_closed_runs() -> None:
    """13 + 12 + 13 + 12 = 50, as with the hours stated, and no blocker."""
    opening = _chain(range(2, 5))
    kept = [(m.month, m.ordinary_hours) for m in opening.accrual.closed_months]
    assert kept == [
        (date(2026, 2, 1), Decimal(160)),
        (date(2026, 3, 1), Decimal(150)),
        (date(2026, 4, 1), Decimal(168)),
    ]
    may = _run(5, opening)
    assert _contribution(may) == Decimal(50)
    assert not _unknown(may)
    stated = _run(5, opening, earlier=(Decimal(160), Decimal(150), Decimal(168)))
    assert stated.period_net == may.period_net
    assert _contribution(stated) == Decimal(50)
    assert {m.ordinary_hours for m in may.closing_state.accrual.closed_months} == {None}


def test_the_hours_the_caller_states_win_zero_included() -> None:
    """Three months at zero hours: only the 12 of May."""
    zero = Decimal(0)
    may = _run(5, _chain(range(2, 5)), earlier=(zero, zero, zero))
    assert _contribution(may) == Decimal(12)


def test_a_month_without_its_hours_is_named_and_nothing_is_paid() -> None:
    """March closed without hours: a blocker names it, no sum of the others."""
    may = _run(5, _chain(range(2, 5), unstated=3))
    (message,) = _unknown(may)
    assert message.endswith("(unknown: 2026-03)")
    assert _contribution(may) == 0
    assert not may.is_payable


def test_a_state_without_the_first_months_names_them() -> None:
    """A state imported after April holds no month of the wait."""
    (message,) = _unknown(_run(5, fresh_tax_year()))
    assert message.endswith("(unknown: 2026-02, 2026-03, 2026-04)")


def test_the_sum_at_the_end_reads_the_closed_month() -> None:
    """Ended on 31 March: 0.060876 x 310 = 18.87, 19."""
    march = _run(3, _chain(range(2, 3)), ended=date(2026, 3, 31))
    sums = [
        i.amount
        for i in march.pay_items
        if getattr(i, "allowance_code", None) == "IMPORTO_SOSTITUTIVO_PREVEDI"
    ]
    assert sums == [Decimal(19)]


def test_a_hire_within_a_month_keeps_the_short_month_too() -> None:
    """Hired on 20 February, nine days: June is the fourth month counted.

    The short month is not one of the three, and its hours are paid with them.
    """
    hired = date(2026, 2, 20)
    opening = _chain(range(2, 6), hired=hired)
    assert len(opening.accrual.closed_months) == 4


def test_only_a_wait_keeps_months() -> None:
    """No hours for who paid the fund before, was hired earlier, or no clause.

    The month stays for the yearly overtime limit alone.
    """
    kept = [
        [m.ordinary_hours for m in _chain(range(2, 3), **change).accrual.closed_months]
        for change in (
            {"before": True},
            {"hired": date(2025, 9, 30)},
            {"ccnl": "edilizia-pmi-confapi-aniem"},
        )
    ]
    assert kept == [[None], [None], [None]]


def test_an_adjustment_keeps_the_months_as_they_are() -> None:
    """A correction of February adds no month."""
    february = _chain(range(2, 3))
    run = PayrollRun.adjustment(2026, 2)
    after = _run(2, february, run=run).closing_state
    assert after.accrual.closed_months == february.accrual.closed_months


def test_the_months_are_stored_and_read_back() -> None:
    """April closed without hours keeps its month, unknown, once read back."""
    april = _run(4, _chain(range(2, 4)), hours=None)
    text = stored_state_to_json(stored_closing_state(april))
    state = stored_state_from_json(text).state
    assert state == april.closing_state
    assert state.accrual.closed_months[-1].ordinary_hours is None
