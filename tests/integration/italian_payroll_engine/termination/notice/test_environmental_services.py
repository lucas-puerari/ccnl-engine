"""Servizi ambientali art. 69: two regimes by the employer, not by the level.

Level C1 (old 4B, levels J to 5), hired on 1 January 2015, dismissed on 31
January 2026, eleven years of service:

- an employer of the ordinary regime (sub-sector ordinary_regime): 60
  calendar days, two monthly pays;
- an employer that applied the CCNL of 10 July 2016 (sub-sector
  ccnl_2016_regime): 90 days, from five to fifteen years, three pays;
- a worker meeting the old-age pension requirements: 8 days in either;
- no regime stated: a missing fact, not the ordinary regime by default.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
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
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED, _ENDED = date(2015, 1, 1), date(2026, 1, 31)


def _run(
    subsector: str | None,
    ground: DismissalGround | None,
    *,
    hired: date = _HIRED,
    level: str = "C1",
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=_ENDED,
            employment=Employment(
                ccnl_id="igiene-ambientale-utilitalia",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    _ENDED,
                    ended_by=TerminationCause.DISMISSAL,
                    just_cause=False,
                    dismissal_ground=ground,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(80), subsector=subsector),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ENDED),)),
        )
    )


def _months(subsector: str | None, ground: DismissalGround | None) -> Decimal:
    result = _run(subsector, ground)
    (decision,) = (
        d for d in result.decisions if d.reason_code == "notice_indemnity_due"
    )
    value = decision.inputs["indemnity_months"]
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("subsector", "ground", "months"),
    [
        ("ordinary_regime", None, Decimal(2)),
        ("ccnl_2016_regime", None, Decimal(3)),
        ("ordinary_regime", DismissalGround.RETIREMENT, Decimal(8) / Decimal(30)),
        ("ccnl_2016_regime", DismissalGround.RETIREMENT, Decimal(8) / Decimal(30)),
    ],
    ids=["ordinary", "regime_2016", "pension", "pension_2016"],
)
def test_the_employer_regime_selects_the_notice(
    subsector: str | None, ground: DismissalGround | None, months: Decimal
) -> None:
    """The regime is the employer's, the 8 days the worker's."""
    assert _months(subsector, ground) == months


@pytest.mark.census("igiene-ambientale-utilitalia")
@pytest.mark.parametrize(
    ("regime", "level", "hire_year", "days", "base", "steps"),
    [
        ("ordinary_regime", "C1", 2025, 30, "2059.93", "0"),
        ("ordinary_regime", "C1", 2015, 60, "2059.93", "62.76"),
        ("ordinary_regime", "B1", 2025, 90, "2440.06", "0"),
        ("ordinary_regime", "B1", 2015, 180, "2440.06", "73.95"),
        ("ccnl_2016_regime", "C1", 2025, 30, "2059.93", "0"),
        # The 10 July 2016 notice variant uses the ordinary January cycle:
        # January 2024 awards 24/36 of 20.92, rounded to 13.95.
        ("ccnl_2016_regime", "C1", 2022, 60, "2059.93", "13.95"),
        ("ccnl_2016_regime", "C1", 2015, 90, "2059.93", "62.76"),
        # 168/36 x 20.92 = 97.63, still the January 2024 award in 2026.
        ("ccnl_2016_regime", "C1", 2010, 120, "2059.93", "97.63"),
    ],
    ids=[
        "lower-30",
        "lower-60",
        "upper-90",
        "upper-180",
        "old-30",
        "old-60",
        "old-90",
        "old-120",
    ],
)
def test_notice_indemnity_for_each_dismissal_band(
    regime: str, level: str, hire_year: int, days: int, base: str, steps: str
) -> None:
    """Arts. 69-70, 2022 pp. 177-178 and consolidated pp. 175-176.

    Per 30 days: January base plus seniority, €10.33 EDR and one twelfth
    of each extra month (EDR in the thirteenth only). Art. 27, consolidated
    p. 92, excludes the €50 integrativa from the indemnity basis.
    """
    individual = Decimal(base) + Decimal(steps)
    global_month = individual + Decimal("10.33")
    ratei = (2 * individual + Decimal("10.33")) / 12
    expected = ((global_month + ratei) * days / 30).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    result = _run(regime, None, hired=date(hire_year, 1, 1), level=level)
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [expected]
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning"
        and item.allowance_code == "INDEMN_INT"
    ] == [Decimal("50.00")]


@pytest.mark.census("igiene-ambientale-utilitalia")
@pytest.mark.parametrize("regime", ["ordinary_regime", "ccnl_2016_regime"])
def test_retirement_keeps_eight_days_in_either_regime(regime: str) -> None:
    """January C1: €2487.6625 x 8/30 = €663.38 (art. 69 c. 5)."""
    result = _run(regime, DismissalGround.RETIREMENT)
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal("663.38")]


def test_an_unstated_regime_is_a_missing_fact() -> None:
    """The regime is the employer's: not stated, the indemnity waits for it."""
    result = _run(None, None)
    (issue,) = (i for i in result.issues if i.code == "notice_regime_unknown")

    assert issue.fact == "subsector"
    assert not [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
