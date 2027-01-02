"""Research agreement: 2002 arts. 6, 24-25, 2024 art. 142 and 2026 arts. 12-13.

The 2017 systematic collection prints arts. 6 and 25 on pp. 30-31 and 86.
The 2024 agreement prints art. 142 on pp. 167-168. The 2026 economic
agreement prints arts. 12-13 on p. 9. On six days the annual paid leave is
30 then 32 after three years; on five days it is 26 then 28. Each credited
month earns one twelfth: 26/12 or 28/12 on five days, 30/12 or 32/12 on six.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.working_time.week.rules import with_week_days
from tests.knowledge.italian_payroll_engine.support import EMPLOYER
from tests.knowledge.italian_payroll_engine.termination.builders import (
    length,
    tfr_quota,
)
from tests.knowledge.italian_payroll_engine.termination.test_ricerca_selected_notice_text import (  # noqa: E501
    _run as research_run,
)

pytestmark = pytest.mark.census("enti-ricerca-aran")

_ID = "enti-ricerca-aran"


@pytest.mark.parametrize(
    ("service", "cause", "expected"),
    [
        (60, TerminationCause.DISMISSAL, (2, 0)),
        (61, TerminationCause.DISMISSAL, (3, 0)),
        (120, TerminationCause.DISMISSAL, (3, 0)),
        (121, TerminationCause.DISMISSAL, (4, 0)),
        (60, TerminationCause.RESIGNATION, (1, 0)),
        (61, TerminationCause.RESIGNATION, (1, 15)),
        (120, TerminationCause.RESIGNATION, (1, 15)),
        (121, TerminationCause.RESIGNATION, (2, 0)),
    ],
)
def test_notice_bands_from_art_25(
    service: int, cause: TerminationCause, expected: tuple[int, int]
) -> None:
    """Two, three, four employer months; half as much on resignation, p. 86."""
    assert length(_ID, "VI", service, cause=cause) == expected


def test_current_salary_in_tfr_is_not_added_twice() -> None:
    """2026 arts. 12-13 p. 9 and table C3 p. 24: 26041.51/12 = 2170.13.

    Three thirteenth instalments: 2170.13 * 3 / 12 = 542.53. The March
    TFR accrual is (2170.13 + 542.53) / 13.5 = 200.94, not a second
    full-month increase or a second thirteenth. This is the TFR regime;
    art. 13 also names TFS, which is not an extra payment on top of TFR.
    """
    result = research_run(TerminationCause.DISMISSAL)
    assert tfr_quota(result) == Decimal("200.94")
    assert sum(
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("base_salary_")
    ) == Decimal("2170.13")


def test_research_salary_at_the_2024_2025_boundary() -> None:
    """Art. 25 C3 PDF p. 58: €29,592.57 / 12 = €2,466.05 through 2024.

    Art. 12 C3 PDF p. 27: €30,370.65 / 12 = €2,530.89 from January 2025.
    Art. 26(2) pp. 36-37 uses the increases matured as of termination.
    """
    base = load_ccnl(_ID).level_by_code("IV").base_salary
    assert base.value_at(date(2024, 12, 31)) == Decimal("2466.05")
    assert base.value_at(date(2025, 1, 1)) == Decimal("2530.89")


@pytest.mark.parametrize(
    ("week", "months", "days"),
    [
        (5, 0, "26"),
        (5, 35, "26"),
        (5, 36, "28"),
        (6, 0, "30"),
        (6, 35, "30"),
        (6, 36, "32"),
    ],
)
def test_annual_paid_leave_with_earlier_service(
    week: int, months: int, days: str
) -> None:
    """Art. 6 cc. 2-5 p. 30; art. 142 c. 1(a) includes prior public service."""
    contract = with_week_days(load_ccnl(_ID), week)
    assert contract.work_rules is not None
    rules = contract.work_rules.leave_rules
    assert rules is not None
    assert rules.annual_days(months, date(2026, 3, 31)) == Decimal(days)
    assert rules.ferie_accrual is not None
    assert rules.ferie_accrual.month_credit == "more_than_half"


def test_fixed_term_months_are_proportional_not_a_second_annual_grant() -> None:
    """Art. 142 c. 1(a), p. 167: six credited months at 26/12 = 13 days."""
    contract = with_week_days(load_ccnl(_ID), 5)
    assert contract.work_rules is not None
    rules = contract.work_rules.leave_rules
    assert rules is not None
    assert rules.annual_days(0, date(2026, 6, 30)) * 6 / 12 == Decimal(13)
    assert rules.annual_days(36, date(2026, 6, 30)) * 6 / 12 == Decimal(14)
    for previous_service, expected in (
        (date(2026, 1, 1), Decimal(26) / 12),
        (date(2020, 1, 1), Decimal(28) / 12),
    ):
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 3),
                payment_date=date(2026, 3, 27),
                employment=Employment(
                    ccnl_id=_ID,
                    level_code="VI",
                    category=WorkerCategory.IMPIEGATO,
                    contract_type=FixedTerm(term_ends_on=date(2026, 6, 30)),
                    employment_period=EmploymentPeriod(date(2026, 1, 1)),
                    seniority=SeniorityFact.since(
                        previous_service, SenioritySource.EMPLOYER_RECORDS
                    ),
                    full_time_week_days=5,
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EMPLOYER,
                facts=PeriodFacts(),
            )
        )
        (balance,) = result.closing_state.accrual.leave.balances
        assert balance.accrued == expected
