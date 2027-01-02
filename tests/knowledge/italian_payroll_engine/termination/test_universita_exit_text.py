"""University exit clauses from the signed 2008, 2024 and 2026 agreements.

The 2008 agreement, p. 32, gives two, three, four months' notice at
five and ten years; resignation halves each band. Its p. 17 pays the
thirteenth accrued through the final effective service day. The 2024
agreement, arts. 18-19 pp. 29-30, and the 2026 agreement, arts. 8-9 p. 7,
restrict end-of-service increases to those accrued at cessation.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import march_run
from tests.knowledge.italian_payroll_engine.support import EMPLOYER
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_LEVEL = "COLLABORATORE"
_CATEGORY = WorkerCategory.IMPIEGATO


def _item(result: PeriodResult, part: str) -> Decimal:
    return next(i.amount for i in result.pay_items if part in i.item_id)


def test_death_pays_the_notice_to_survivors() -> None:
    """2008 art. 42 c. 3 p. 32: after eight years, three monthly pays.

    Monthly pay is 1,949.99 tabular plus 182.26 Ateneo; the continuing
    thirteenth contributes 1,949.99 / 12 per month of notice. Three
    months round to 6,884.25 euros.
    """
    result = terminate(
        Leaver(_ID, _LEVEL, date(2018, 1, 1), _CATEGORY),
        date(2026, 3, 31),
        TerminationCause.DEATH,
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("6884.25")


def test_dismissal_notice_by_years_of_service() -> None:
    """2008 art. 43 c. 1 PDF p. 32: "fino a 5" two, to 10 three, then four.

    Five whole years are still in the first band. Dismissed after two years,
    the worker is owed two months of 2,132.25 and two twelfths of the
    thirteenth, 1,949.99: 4,264.50 + 325.00 = 4,589.50.
    """
    assert [
        length(_ID, _LEVEL, m, _CATEGORY, TerminationCause.DISMISSAL)
        for m in (1, 60, 61, 120, 121)
    ] == [(2, 0), (2, 0), (3, 0), (3, 0), (4, 0)]
    result = terminate(
        Leaver(_ID, _LEVEL, date(2024, 1, 1), _CATEGORY), date(2026, 3, 31)
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("4589.50")


def test_resignation_halves_each_notice_band() -> None:
    """2008 art. 43 c. 2 p. 32: 2/2=1, 3/2=1.5, 4/2=2 months."""
    assert [
        length(_ID, _LEVEL, m, _CATEGORY, TerminationCause.RESIGNATION)
        for m in (60, 61, 121)
    ] == [(1, 0), (1, 15), (2, 0)]
    result = terminate(
        Leaver(_ID, _LEVEL, date(2018, 1, 1), _CATEGORY),
        date(2026, 3, 31),
        TerminationCause.RESIGNATION,
    )
    assert decision(result, "notice_withheld_from_worker").amount == Decimal("3442.12")


def test_the_2026_tabular_increase_enters_university_notice() -> None:
    """2026 art. 8 p. 7: 43.41 more than 2025's 1,906.58 a month.

    At eight years the employer owes three months of current 2,132.25,
    plus three twelfths of the current tabular 1,949.99: 6,884.25.
    """
    result = terminate(
        Leaver(_ID, _LEVEL, date(2018, 1, 1), _CATEGORY),
        date(2026, 3, 31),
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("6884.25")


def test_probation_exit_keeps_the_accrued_thirteenth() -> None:
    """2008 art. 20 c. 9 p. 17: a whole March accrues 1,949.99 / 12 = 162.50."""
    end = date(2026, 3, 31)
    result = march_run(
        _ID,
        _LEVEL,
        _CATEGORY,
        period=EmploymentPeriod(
            date(2026, 3, 1), end, TerminationCause.RESIGNATION, probation_until=end
        ),
    )
    assert _item(result, "extra_month_thirteenth") == Decimal("162.50")


@pytest.mark.parametrize(
    ("year", "salary", "quota"),
    # Keep identifiers already cited in the census when updating the quota.
    [
        pytest.param(2026, "1949.99", "181.02", id="2026-1949.99-194.06"),
        pytest.param(2027, "1986.30", "184.62", id="2027-1986.30-197.90"),
    ],
)
def test_only_increases_accrued_before_exit_enter_tfr(
    year: int, salary: str, quota: str
) -> None:
    """2024 arts. 18-19 pp. 29-30; 2026 arts. 8-9 p. 7.

    2024 table B2 gives 1,906.58 for 2025; the 2026/27 tables give
    1,949.99 and 1,986.30. The current Ateneo amounts are 182.26 and
    188.83 per month. With no opening state, the exit settles January
    through March thirteenth ratei: 1,949.99 * 3/12 = 487.50 and
    1,986.30 * 3/12 = 496.58. The TFR quota is therefore
    (2,132.25 + 487.50) x 6.91% = 181.02 and
    (1,986.30 + 188.83 + 496.58) x 6.91% = 184.62.
    No later increase or second severance accrual enters either exit.
    """
    end = date(year, 3, 31)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=end,
            employment=Employment(
                ccnl_id=_ID,
                level_code=_LEVEL,
                category=_CATEGORY,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    date(year, 1, 1), end, TerminationCause.RESIGNATION
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    assert _item(result, "base_salary") == Decimal(salary)
    assert _item(result, "tfr_") == Decimal(0)
    (accrual,) = (d for d in result.decisions if d.capability == "tfr")
    assert accrual.inputs["quota"] == Decimal(quota)
    assert accrual.inputs["account"] == "inps_notional"
    assert not [
        c
        for c in result.contribution_breakdown.components
        if c.name == "tfr_only_employer"
    ]
