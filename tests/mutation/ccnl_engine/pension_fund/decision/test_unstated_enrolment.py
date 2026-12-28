"""An enrolment the caller does not state, in a fund the CCNL names.

Domestic work has no fund of its own: Laborfonds takes the workers of
Trentino-Alto Adige alone, so a worker not stated as a member is none.  On
the CCNL of commerce, whose fund is Fon.Te., the run asks for the fact.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.inputs import ContributableHours, Permanent, WeeklyHours

_ENGINE = PayrollEngine.bundled()


@pytest.mark.parametrize(
    ("ccnl_id", "level", "asked"),
    [
        ("lavoro-domestico-convivente", "CS", False),
        ("lavoro-domestico-non-convivente", "CS", False),
        ("commercio-confcommercio", "4", True),
    ],
)
def test_only_a_ccnl_with_its_own_fund_asks(
    ccnl_id: str, level: str, *, asked: bool
) -> None:
    """The blocker names the fact ``pension_fund``."""
    result = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=Permanent(),
                weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(120))),
        )
    )

    assert ("pension_fund" in {issue.fact for issue in result.issues}) is asked
