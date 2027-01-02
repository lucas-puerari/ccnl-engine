"""Fiori recisi: health fund, March settlement, Sunday holidays, trasferta.

CCNL ANCEF of 30 March 2023.  Art. 29 (PDF p. 21): permits not taken "saranno
pagati con la retribuzione di fatto del mese di marzo dell'anno successivo".
Art. 31 (p. 22): a holiday on a Sunday pays one more day, and so does 4
November, moved to a Sunday.  Art. 39 d (p. 25): a share of 1/26 of the month
by the hours of the mission, 20/40/60% in Italy and 30/50/70% abroad.  Art.
54 (pp. 32-33): EST for the permanent workers, 10 euro of the firm and 2 of
the worker; a firm that omits it pays 16.00 "per 14 mensilità".

Level 3: 1,792.57 a month.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import LeaveBucket, TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    LeaveBalance,
    NoPensionFund,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE, regular_period

_FIORI = "fiori-recisi-ancef"
pytestmark = pytest.mark.census("fiori-recisi-ancef")


def _funds(
    run: PayrollRun, contract: Permanent | FixedTerm, funds: frozenset[str]
) -> dict[str, Decimal]:
    hired = date(2025, 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 18),
            employment=Employment(
                ccnl_id=_FIORI,
                level_code="3",
                contract_type=contract,
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=funds),
        )
    )
    return {
        i.item_id.replace(f"_2026-{run.month:02d}-{run.run_kind}", ""): i.amount
        for i in result.pay_items
        if "fondo_est" in i.item_id
    }


@pytest.mark.parametrize(
    ("contract", "paid"),
    [
        (
            Permanent(),
            {"fondo_est_er": "10.00", "fondo_est_emp": "2.00"},
        ),
        (FixedTerm(), {}),
    ],
    ids=["permanent", "fixed-term"],
)
def test_the_contribution_to_the_fund(
    contract: Permanent | FixedTerm, paid: dict[str, str]
) -> None:
    """March 2026, a firm enrolled in EST; the 10% solidarity is the law's."""
    charged = _funds(PayrollRun.regular(2026, 3), contract, frozenset({"fondo_est"}))
    charged.pop("fondo_est_solidarity", None)

    assert charged == {k: Decimal(v) for k, v in paid.items()}


@pytest.mark.parametrize(
    "run",
    [PayrollRun.regular(2026, 3), PayrollRun.thirteenth(2026, 12)],
    ids=["march", "thirteenth"],
)
def test_the_element_in_place_of_the_fund(run: PayrollRun) -> None:
    """A firm without EST pays 16.00, in the extra month too."""
    paid = _funds(run, Permanent(), frozenset())

    assert list(paid.values()) == [Decimal("16.00")]


def _with_hours_of_2025(month: int) -> PeriodResult:
    zero = PeriodState.zero()
    balance = LeaveBalance(LeaveBucket.ROL, 2025, Decimal(40 * 12), Decimal(0))
    leave = replace(zero.accrual.leave, balances=(balance,))
    return regular_period(
        ccnl_id=_FIORI,
        level_code="3",
        month=month,
        opening_state=replace(zero, accrual=replace(zero.accrual, leave=leave)),
    )


@pytest.mark.parametrize(
    ("month", "paid"), [(2, "0"), (3, "421.78")], ids=["february", "march"]
)
def test_the_permits_are_paid_with_march(month: int, paid: str) -> None:
    """40 hours of 2025 at the March pay: 1,792.57 / 170 x 40 = 421.78."""
    result = _with_hours_of_2025(month)
    items = [i.amount for i in result.pay_items if i.item_id.startswith("leave_")]

    assert sum(items, Decimal(0)) == Decimal(paid)


@pytest.mark.parametrize(
    ("month", "paid"), [(10, "0"), (11, "137.89")], ids=["october", "november"]
)
def test_the_holidays_on_a_sunday(month: int, paid: str) -> None:
    """1 November 2026 is a Sunday and takes 4 November: 2 x 1,792.57 / 26."""
    result = regular_period(ccnl_id=_FIORI, level_code="3", month=month)
    items = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]

    assert sum(items, Decimal(0)) == Decimal(paid)


@pytest.mark.parametrize(
    ("hours", "abroad", "paid"),
    [
        (5, False, "0"),
        (8, False, "13.79"),
        (20, False, "27.58"),
        (30, False, "41.37"),
        (8, True, "20.68"),
        (20, True, "34.47"),
        (30, True, "48.26"),
    ],
    ids=["5h", "8h", "20h", "30h", "8h-abroad", "20h-abroad", "30h-abroad"],
)
def test_the_share_of_the_day_on_a_mission(
    hours: int, paid: str, *, abroad: bool
) -> None:
    """1,792.57 / 26 = 68.945 a day, by the share of the band."""
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        mission_hours=Decimal(hours),
        abroad=abroad,
    )
    result = regular_period(ccnl_id=_FIORI, level_code="3", month=3, events=(event,))
    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert sum(items, Decimal(0)) == Decimal(paid)
