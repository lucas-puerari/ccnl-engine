"""Agenti immobiliari FIAIP, official text of 19 May 2025 (EBNAIP copy).

Art. 11 (PDF p. 23): the QSC is 1.90% of the monthly pay on 14 months, 0.30%
from the worker and 1.60% from the employer, and the employer adds "una Quota
Forfetaria obbligatoria di € 12,00 mensili, per dodici mensilità".  Art. 160
(p. 96): the daily quota is the month over 26.  Art. 186 (p. 105): one quota
off for each day of unjustified absence.  Art. 110 (p. 73): a holiday on a
Sunday adds 1/26; art. 112 (p. 74) pays 4 November the same way.  Art. 131
(pp. 82-83): "una diaria di € 13,00 [...] per missioni eccedenti le 8 (otto)
ore e fino alle 24 [...] di € 26,00 [...] oltre"; 10% less past a month.  Art.
163 (pp. 97-98): una tantum of 100.00 in May 2026 at level IV, whole to who was
hired before 2024, by the months up to 1 May 2025 to who was hired after.

Level IV, 1,782.68 a month in 2026: 1,782.68 / 26 = 68.56; the QSC is 5.35 and
28.52.  The signed accord of the renewal gives other dates for the una tantum:
the definitive text is followed.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.events import AbsenceEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.results import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("agenti-immobiliari-fiaip")

_FUNDS = EmployerProfile(
    headcount=Headcount(20),
    contractual_funds=frozenset({"ebnaip_qsc", "ebnaip_quota_forfetaria"}),
)


def _run(
    *events: WorkEvent,
    month: int = 3,
    run: PayrollRun | None = None,
    hired: date = date(2025, 1, 1),
    employer: EmployerProfile | None = None,
) -> PeriodResult:
    return commercio_run(
        *events,
        month=month,
        run=run,
        employer=employer,
        ccnl_id="agenti-immobiliari-fiaip",
        level_code="IV",
        employment_period=EmploymentPeriod(hired),
    )


def _posted(result: PeriodResult, account: AccountKind) -> list[Decimal]:
    return sorted(e.amount for e in result.ledger_entries if e.account is account)


@pytest.mark.parametrize(
    "reason", [None, "unjustified_absence"], ids=["unpaid", "unjustified"]
)
def test_a_day_off_the_pay_is_a_twenty_sixth(reason: str | None) -> None:
    """One day of 1,782.68 / 26."""
    event = AbsenceEvent(date(2026, 3, 4), Decimal(8), working_days=1, reason=reason)
    (decision,) = [d for d in _run(event).decisions if d.capability == "absence"]

    assert decision.amount == Decimal("-68.56")


@pytest.mark.parametrize(
    ("run", "employer", "employee"),
    [
        # 1.60% and the flat 12.00, then 0.30%
        (PayrollRun.regular(2026, 3), ["12.00", "28.52"], ["5.35"]),
        # the thirteenth has no flat quota
        (PayrollRun.thirteenth(2026, 12), ["28.52"], ["5.35"]),
    ],
    ids=["month", "thirteenth"],
)
def test_the_ebnaip_quotas(
    run: PayrollRun, employer: list[str], employee: list[str]
) -> None:
    """The QSC on every pay of the 14, the flat quota on the twelve months."""
    result = _run(
        run=run, month=12 if run.month is None else run.month, employer=_FUNDS
    )
    paid = (
        _posted(result, AccountKind.BILATERAL_FUND_EMPLOYER),
        _posted(result, AccountKind.BILATERAL_FUND_EMPLOYEE),
    )

    assert paid == (
        [Decimal(a) for a in employer],
        [Decimal(a) for a in employee],
    )


@pytest.mark.parametrize(
    ("hired", "paid"),
    # whole, and 7 of the 16 months from January 2024 to April 2025
    [(date(2023, 3, 1), "100.00"), (date(2024, 10, 1), "43.75")],
    ids=["before-2024", "from-2024"],
)
def test_the_una_tantum_of_may_2026(hired: date, paid: str) -> None:
    """Art. 163: by the date of hire."""
    (decision,) = [
        d for d in _run(month=5, hired=hired).decisions if d.capability == "una_tantum"
    ]

    assert decision.amount == Decimal(paid)


def test_ognissanti_and_4_november_on_a_sunday() -> None:
    """1 November 2026 is a Sunday and holds both: 2 x 1,782.68 / 26."""
    result = _run(month=11)

    assert amounts(result, "sunday_holiday") == [Decimal("137.13")]


@pytest.mark.parametrize(
    ("hours", "over_month", "daily"),
    [(20, False, "13.00"), (30, False, "26.00"), (30, True, "23.40")],
    ids=["8-to-24", "over-24", "over-a-month"],
)
def test_the_diaria_of_a_mission(*, hours: int, over_month: bool, daily: str) -> None:
    """Art. 131: by the hours; the event states its TFR base, the CCNL none."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        mission_hours=Decimal(hours),
        mission_over_month=over_month,
        tfr_base="none",
    )

    assert amounts(_run(event), "2026-03-regular_evt0") == [Decimal(daily)]
