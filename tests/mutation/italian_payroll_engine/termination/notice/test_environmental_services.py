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


def _run(subsector: str | None, ground: DismissalGround | None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=_ENDED,
            employment=Employment(
                ccnl_id="igiene-ambientale-utilitalia",
                level_code="C1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    _ENDED,
                    ended_by=TerminationCause.DISMISSAL,
                    just_cause=False,
                    dismissal_ground=ground,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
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


def test_an_unstated_regime_is_a_missing_fact() -> None:
    """The regime is the employer's: not stated, the indemnity waits for it."""
    result = _run(None, None)
    (issue,) = (i for i in result.issues if i.code == "notice_regime_unknown")

    assert issue.fact == "subsector"
    assert not [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
