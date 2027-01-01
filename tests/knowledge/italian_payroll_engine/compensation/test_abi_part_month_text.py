"""The month of hire or exit of bank staff, read on Art. 114 c. 15 ABI.

The signed text prices a day at "1/360 della retribuzione annua": a share of the
days of the year. Our declared reading pays one thirtieth of the month for each
calendar day employed.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NaspiCase,
    NoPensionFund,
    Permanent,
    TerminationCause,
    WorkerCategory,
)


def _amounts(
    period: EmploymentPeriod, month: int, *events: NoticeIndemnityEvent
) -> dict[str, Decimal]:
    """Pay a 3A1 clerk for one month of 2026.

    Returns:
        The amount of each kind of line of pay.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=period,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )
    return {item.kind: item.amount for item in result.pay_items}


@pytest.mark.parametrize(
    ("started", "ended", "month", "pay"),
    [
        (date(2024, 1, 1), date(2026, 3, 27), 3, "2468.11"),  # 2742.34 x 27 / 30
        (date(2024, 1, 1), date(2026, 3, 30), 3, "2742.34"),  # thirty thirtieths
        (date(2026, 3, 23), None, 3, "731.29"),  # 2742.34 x 8 / 30
        (date(2024, 1, 1), date(2026, 2, 28), 2, "2715.28"),  # the whole month
    ],
)
def test_a_part_month_is_paid_by_thirtieths(
    started: date, ended: date | None, month: int, pay: str
) -> None:
    """Each calendar day employed is one thirtieth of the month."""
    cause = None if ended is None else TerminationCause.RESIGNATION
    period = EmploymentPeriod(started, ended, cause)
    assert _amounts(period, month)["base_salary_earning"] == Decimal(pay)


@pytest.mark.parametrize("day", [13, 27])
def test_a_protected_resignation_completes_the_month(day: int) -> None:
    """Art. 88 c. 3: pay "fino al termine del mese in corso", no more than that."""
    ended = date(2026, 2, day)
    period = EmploymentPeriod(
        date(2024, 1, 1),
        ended,
        TerminationCause.RESIGNATION,
        naspi_case=NaspiCase.PROTECTED_MATERNITY,
    )
    paid = _amounts(
        period, 2, NoticeIndemnityEvent(ended, protected_resignation_certified=True)
    )
    whole = paid["base_salary_earning"] + paid["notice_indemnity_item"]
    assert whole == Decimal("2715.28")
