"""The non-convivente full time is the 40 hours of the CCNL, unless stated.

CCNL lavoro domestico of 28 October 2025, art. 14 c. 1 lett. b): "8 ore
giornaliere [...] per un totale di 40 ore settimanali [...] per i lavoratori
non conviventi"; table C gives their minimum by the hour.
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
from italian_payroll_engine.inputs import (
    ContributableHours,
    Permanent,
    SharedWeeklyHours,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_ENGINE = PayrollEngine.bundled()


def _march(
    ccnl: str, weekly: int, full_time: int | None, job: int | None = None
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="B",
                seniority=new_hire(),
                weekly_hours=(
                    WeeklyHours(Decimal(weekly))
                    if job is None
                    else SharedWeeklyHours(Decimal(weekly), Decimal(job))
                ),
                full_time_weekly_hours=(
                    None if full_time is None else WeeklyHours(Decimal(full_time))
                ),
                roles=frozenset(),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(Decimal(weekly * 52) / 12)
            ),
        )
    )


def _missing(result: PeriodResult) -> set[str]:
    return {b.detail for b in result.blockers if b.code == "missing_fact"}


def test_twenty_hours_are_paid_as_twenty_of_forty() -> None:
    """The 40-hour minimum 1215.07 x 20 / 40 = 607.54, as with 40 hours stated."""
    derived = _march("lavoro-domestico-non-convivente", 20, None)
    stated = _march("lavoro-domestico-non-convivente", 20, 40)

    assert derived.period_gross == stated.period_gross == Decimal("607.54")
    assert derived.period_net == stated.period_net
    assert "full_time_weekly_hours" not in _missing(derived)


def test_a_stated_full_time_is_kept() -> None:
    """A household that states 30 hours of full time pays 20 of 30: 810.05."""
    result = _march("lavoro-domestico-non-convivente", 20, 30)

    assert result.period_gross == Decimal("810.05")


@pytest.mark.parametrize(
    ("ccnl", "weekly", "job", "full", "gross"),
    [
        ("lavoro-domestico-convivente", 30, 54, None, "546.20"),
        ("lavoro-domestico-convivente", 20, 40, None, "491.58"),
        ("lavoro-domestico-convivente", 20, 40, 50, "393.26"),
        ("lavoro-domestico-non-convivente", 20, 30, None, "607.54"),
        ("lavoro-domestico-convivente-orario-ridotto", 15, 30, None, "351.13"),
    ],
)
def test_a_shared_job_is_the_full_time_of_a_monthly_pay(
    ccnl: str, weekly: int, job: int, full: int | None, gross: str
) -> None:
    """Art. 8 c. 4: 983.16 x 30 / 54 = 546.20, 983.16 x 20 / 40 = 491.58.

    A stated full time is kept, 983.16 x 20 / 50 = 393.26; the hourly table
    pays 20 of its 40 hours and the reduced week shares its pay on its own.
    """
    result = _march(ccnl, weekly, full, job)

    assert result.period_gross == Decimal(gross)
    assert "full_time_weekly_hours" not in _missing(result)


@pytest.mark.parametrize(
    ("ccnl", "weekly"),
    [
        ("lavoro-domestico-non-convivente", 45),
        ("lavoro-domestico-convivente", 40),
    ],
)
def test_the_fact_stays_missing_where_the_ccnl_week_does_not_decide(
    ccnl: str, weekly: int
) -> None:
    """Hours past the 40 of the CCNL; a convivente, whose table is monthly."""
    assert "full_time_weekly_hours" in _missing(_march(ccnl, weekly, None))
