"""Art. 114(10), signed PDF p. 270, CNEL 221747.

Two unspent weekday hours at 3A1 pay as overtime on exit: March 2026
monthly EUR 2742.34 / hourly divisor 204.92 * 2 * 1.25 = EUR 33.46.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("bancari-abi")


def _period(
    *, ended: bool, cashout: bool, banked: bool, opening: PeriodState | None = None
) -> PeriodResult:
    start = date(2025, 1, 1)
    month = 3 if ended or cashout else 2
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 20),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(),
                roles=(
                    frozenset({"bank_cashout_long_absence"}) if cashout else frozenset()
                ),
                employment_period=EmploymentPeriod(
                    start, date(2026, 3, 20) if ended else None
                ),
                seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                events=(
                    OvertimeEvent(
                        date(2026, 2, 10),
                        Decimal(2),
                        kind=OvertimeKind.WEEKDAY,
                        weekly_hours_before=Decimal(37),
                        banked=True,
                    ),
                )
                if banked
                else (),
            ),
            opening_state=opening if opening is not None else _opening(),
        )
    )


def _opening() -> PeriodState:
    state = fresh_tax_year(2026)
    return replace(state, accrual=replace(state.accrual, leave=LeaveAccount()))


@pytest.mark.parametrize(("ended", "cashout"), [(True, False), (False, True)])
def test_exit_or_elected_long_absence_settles_unspent_overtime(
    ended: bool, cashout: bool
) -> None:
    """The signed overtime rate is 25%; neither banked hour was taken."""
    first = _period(ended=False, cashout=False, banked=True)
    paid = _period(
        ended=ended, cashout=cashout, banked=False, opening=first.closing_state
    )
    assert [
        item.amount
        for item in paid.pay_items
        if item.item_id.startswith("leave_banca_ore_")
    ] == [Decimal("33.46")]
    assert (
        paid.closing_state.accrual.leave.balance(
            LeaveBucket.BANCA_ORE, 2026
        ).residual_twelfths
        == 0
    )
