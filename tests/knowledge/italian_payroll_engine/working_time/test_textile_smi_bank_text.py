"""SMI art. 37 (signed 2022 PDF p. 57), banked overtime.

At level 3 in March 2026 the hourly ERN is EUR 1,853.17 / 173.
Four banked weekday hours of the first five pay only their 35% premium:
4 x 1,853.17 / 173 x .35 = EUR 15.00, not the ordinary hour.
Two banked hours after five weekly overtime hours pay 45%: EUR 9.64.
The six ordinary hours go to the account, not to today's gross.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.services import accrue_banked
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_two_tiers_keep_their_own_premium_when_banked() -> None:
    """The two weekly overtime tiers keep their separate premiums.

    2022 p. 56: the first five weekly hours earn 35%, later hours
    45%. Renewal p. 12 requires a written bank election. One earlier
    hour in the week precedes these six, so four hours at 35% and two
    at 45% pay 4 x 1853.17 / 173 x .35 = 15.00 plus
    2 x 1853.17 / 173 x .45 = 9.64; without that earlier hour
    five at 35% and one at 45% would pay 23.57.
    """
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            OvertimeEvent(
                date(2026, 3, 10),
                Decimal(4),
                banked=True,
                weekly_hours_before=Decimal(40),
            ),
            OvertimeEvent(
                date(2026, 3, 11),
                Decimal(2),
                banked=True,
                weekly_hours_before=Decimal(45),
            ),
        ),
    )
    assert [item.amount for item in result.pay_items if "_evt" in item.item_id] == [
        Decimal("15.00"),
        Decimal("9.64"),
    ]
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal(6)


def test_part_time_supplementary_hours_pay_premium_and_bank_base() -> None:
    """Four supplementary hours: 4 x EUR 1,853.17 / 173 x 24% = EUR 10.28.

    Their ordinary hours (4 x EUR 1,853.17 / 173 = EUR 42.85)
    go to the bank instead of today's pay, just as overtime hours do.
    """
    hired = date(2026, 1, 1)
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(hired, None),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    event = OvertimeEvent(
        date(2026, 3, 10), Decimal(4), kind=OvertimeKind.SUPPLEMENTARY, banked=True
    )
    result = regular_period(employment=worker, year=2026, month=3, events=(event,))
    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal("10.28")
    ]
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal(4)


def test_annual_bank_limit() -> None:
    """Declared reading of R 12: 40 replaces struck 32.

    This includes part-time supplementary hours. At level 3, 40 saved
    base hours represent 40 x EUR 1,853.17 / 173 = EUR 428.48;
    the 41st must not be banked.
    """
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    banked = OvertimeEvent(
        date(2026, 3, 10), Decimal(32), kind=OvertimeKind.SUPPLEMENTARY, banked=True
    )
    next_hours = OvertimeEvent(
        date(2026, 3, 11), Decimal(8), kind=OvertimeKind.SUPPLEMENTARY, banked=True
    )
    over = OvertimeEvent(
        date(2026, 3, 12), Decimal(1), kind=OvertimeKind.SUPPLEMENTARY, banked=True
    )
    account = accrue_banked(LeaveAccount(), work.leave_rules, (banked, next_hours))
    assert account.balance(LeaveBucket.BANCA_ORE, 2026).accrued == Decimal(40)
    with pytest.raises(InvalidInputError, match="annual limit"):
        accrue_banked(account, work.leave_rules, (over,))
    bank_rule = work.leave_rules.banked_overtime
    assert bank_rule is not None
    unlimited = work.leave_rules.model_copy(
        update={
            "banked_overtime": bank_rule.model_copy(update={"max_hours_per_year": None})
        }
    )
    assert (
        accrue_banked(account, unlimited, (over,))
        .balance(LeaveBucket.BANCA_ORE, 2026)
        .accrued
        == 41
    )
    other_year = OvertimeEvent(
        date(2027, 3, 10), Decimal(1), kind=OvertimeKind.SUPPLEMENTARY, banked=True
    )
    assert (
        accrue_banked(account, work.leave_rules, (other_year,))
        .balance(LeaveBucket.BANCA_ORE, 2027)
        .accrued
        == 1
    )
