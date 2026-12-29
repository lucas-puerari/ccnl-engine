"""An extended certificate settles previously closed waiting days.

Acconciatura-estetica-confartigianato, operaio level 3: 28 January to
6 February is ten calendar days. Three payable waiting days (28-30
January), of eight hours at 1,472.00 / 173, yield EUR 204.21. A
certificate ending 31 January is four days and earns EUR 0 in January.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import SicknessItem
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(month: int, end: date, opening: PeriodState) -> PeriodResult:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code="3",
        seniority=new_hire(),
        opening_state=opening,
        events=(sickness_episode("certificate", date(2026, 1, 28), end),),
        category=WorkerCategory.OPERAIO,
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _carenza(result: PeriodResult) -> Decimal:
    return sum(
        (item.amount for item in result.pay_items if "_crnz" in item.item_id),
        Decimal(0),
    )


def test_extension_settles_closed_waiting_days_once() -> None:
    """EUR 0 + 204.21 equals EUR 204.21 paid when January knew the end.

    Three carenza days at the run's daily quota: 204.21 EUR. March has no
    overlapping days and cannot pay the same adjustment again.
    """
    early = _run(1, date(2026, 2, 6), PeriodState.zero())
    late = _run(1, date(2026, 1, 31), PeriodState.zero())
    assert _carenza(early) == Decimal("204.21")
    assert _carenza(late) == Decimal(0)
    early_feb = _run(2, date(2026, 2, 6), early.closing_state)
    late_feb = _run(2, date(2026, 2, 6), late.closing_state)
    assert _carenza(early_feb) == Decimal(0)
    assert _carenza(late_feb) == Decimal("204.21")
    (adjusted,) = (
        item for item in late_feb.pay_items if "_crnz_extension" in item.item_id
    )
    assert isinstance(adjusted, SicknessItem)
    (entry,) = (
        entry
        for entry in late_feb.ledger_entries
        if entry.source_item_id == adjusted.item_id
    )
    assert (entry.account, entry.pay_item_kind, entry.amount) == (
        AccountKind.CASH_EARNINGS,
        "sickness_item",
        Decimal("204.21"),
    )
    assert late_feb.closing_state.accrual.sickness_episodes[0].certified_until == date(
        2026, 2, 6
    )
    (decision,) = (
        decision
        for decision in late_feb.decisions
        if decision.reason_code == "sickness_carenza_extension"
    )
    assert (decision.inputs["episode_id"], decision.inputs["closed_until"]) == (
        "certificate",
        "2026-01-31",
    )
    assert all(
        decision.reason_code != "sickness_carenza_extension"
        for decision in early_feb.decisions
    )
    march = _run(3, date(2026, 3, 2), late_feb.closing_state)
    assert _carenza(march) == Decimal(0)
    assert all(
        decision.reason_code != "sickness_carenza_extension"
        for decision in march.decisions
    )
