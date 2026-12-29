"""2013 arts. 81-82, PDF p. 59: a banked hour earns cash and rest.

Level 4: April 2026 EUR 1,468.88 / 173; a weekday and a holiday banked
hour each pay 5% now: EUR 0.42 each, EUR 0.84 together (rounded per
event). December 2026 EUR 1,528.88 / 173: unused weekday EUR 11.93
(1.30 + 0.05), unused holiday EUR 12.81 (1.40 + 0.05), together EUR 24.74.
Taking the earlier weekday hour leaves the holiday tier, EUR 12.81
(1.45 x 1528.88 / 173).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    LeaveBucket,
    LeaveTakenEvent,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-assiv")
_BANK = LeaveBucket.BANCA_ORE
_HIRED = date(2025, 1, 1)


def _run(
    month: int,
    *events: WorkEvent,
    opening: PeriodState | None = None,
    ended: date | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="vigilanza-privata-assiv",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
            opening_state=opening or fresh_tax_year(2026),
        )
    )


def _bank(result: PeriodResult) -> LeaveBalance:
    return next(
        b for b in result.closing_state.accrual.leave.balances if b.bucket is _BANK
    )


def _paid(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("leave_banca_ore")),
        Decimal(0),
    )


def test_two_banked_hours_pay_five_percent_now_and_their_own_tiers_later() -> None:
    """The two hours retain separate 30% and 40% rates; neither gets 35%."""
    april = _run(
        4,
        OvertimeEvent(date(2026, 4, 8), Decimal(1), banked=True),
        OvertimeEvent(
            date(2026, 4, 9), Decimal(1), kind=OvertimeKind.HOLIDAY, banked=True
        ),
    )
    premiums = (i.amount for i in april.pay_items if "_evt" in i.item_id)
    assert sum(premiums, Decimal(0)) == Decimal("0.84")
    balance = _bank(april)
    assert balance.residual == Decimal(2)
    assert balance.premium_twelfths == Decimal("8.40")
    state = fresh_tax_year(2026, leave_balances=(balance,))
    december = _run(12, opening=state)
    assert _paid(december) == Decimal("24.74")


def test_one_rested_hour_leaves_its_proportional_kind_premiums() -> None:
    """The oldest 30% hour is used; the 40% holiday hour stays intact."""
    april = _run(
        4,
        OvertimeEvent(date(2026, 4, 8), Decimal(1), banked=True),
        OvertimeEvent(
            date(2026, 4, 9), Decimal(1), kind=OvertimeKind.HOLIDAY, banked=True
        ),
    )
    opening = fresh_tax_year(2026, leave_balances=(_bank(april),))
    december = _run(
        12, LeaveTakenEvent(date(2026, 12, 8), _BANK, Decimal(1)), opening=opening
    )
    assert _paid(december) == Decimal("12.81")
    assert _bank(december).premium_twelfths == Decimal("4.80")


def test_end_of_employment_pays_unused_hours_with_their_tier() -> None:
    """Two weekday hours at June's rounded EUR 8.49 x 2 x 1.35 = 22.92."""
    april = _run(4, OvertimeEvent(date(2026, 4, 8), Decimal(2), banked=True))
    opening = fresh_tax_year(2026, leave_balances=(_bank(april),))
    june = _run(6, opening=opening, ended=date(2026, 6, 30))
    assert _paid(june) == Decimal("22.92")
