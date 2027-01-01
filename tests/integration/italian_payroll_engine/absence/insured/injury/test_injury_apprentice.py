"""The injury integration of apprentices (Confesercenti art. 189, Sport art. 105).

"Per gli apprendisti le misure previste dai punti 2) e 3) del precedente
comma sono fissate rispettivamente nell'80% e nel 90%": the bands of
points 2) and 3) drop from 90% and 100% to 80% and 90%; the waiting days
of point 1) stay at 60%. The pay has one extra month: the INAIL
day is 100 x 13 / 12 for both.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _intg(contract: Permanent | Apprentice) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="terziario-confesercenti",
                level_code="IV",
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(
                events=(WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31)),)
            ),
        )
    )
    lines = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}
    return lines.get("intg", Decimal(0))


def test_the_run_selects_the_apprentice_bands() -> None:
    """The same March injury tops up an apprentice less than a permanent worker.

    INAIL covers the 80% of the first days by itself: the apprentice has none.
    """
    assert _intg(Apprentice(months_elapsed=6, track="standard")) < _intg(Permanent())
