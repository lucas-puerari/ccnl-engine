"""Tessile: the quotas of the thirteenth in the INPS sickness indemnity.

CCNL of 31 January 2022 art. 94, nota a verbale (PDF p. 99), repeated by the
renewal of 11 November 2024 (PDF p. 21): "Il trattamento assistenziale
integrativo dell'indennità di malattia [...] non è comprensivo delle quote
afferenti la tredicesima mensilità e le retribuzioni differite ad essa
equiparate che sono invece a carico dell'INPS".

An operaio of level 4, 1,938.95 a month, hired on 1 January 2026 and sick for
the whole of June.  INPS pays on a twenty-sixth of the month, 74.575, and on a
twelfth of it over 25, 6.463, for the thirteenth: 15 weekdays at 50% and 8 at
66.66% (from the 21st day) are 1,039.95, of which 82.94 for the thirteenth.
The first three days are of the firm, 223.73.  The top-up counts the rest alone:
1,938.95 - 223.73 - (1,039.95 - 82.94) / 0.9051 = 657.87; with the whole
indemnity it was 566.23.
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
    PeriodResult,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    Weekday,
    WorkerCategory,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

_HIRED = date(2026, 1, 1)
_PAY = Decimal("1938.95")


def _run(run: PayrollRun, state: PeriodState, *events: SicknessEpisode) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 20),
            opening_state=state,
            employment=Employment(
                ccnl_id="tessile-smi",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_rest_day=Weekday.SUNDAY,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005", events=events),
        )
    )


def _sum(result: PeriodResult, part: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if part in i.item_id), Decimal(0))


@pytest.mark.census("tessile-smi")
@pytest.mark.parametrize(
    ("base", "inps", "top_up", "withheld"),
    [
        pytest.param(
            InpsSicknessBase(_PAY, Decimal(0), paid_days=26),
            "1039.95",
            "657.87",
            "82.94",
            id="base-stated",
        ),
        pytest.param(None, "957.00", "657.88", "0", id="daily-pay-alone"),
    ],
)
def test_the_quota_is_paid_by_inps_and_withheld_once(
    base: InpsSicknessBase | None, inps: str, top_up: str, withheld: str
) -> None:
    """Out of the top-up of June, then out of the thirteenth of December.

    Without the pay of the month before INPS pays on the daily pay, which holds
    no quota: nothing is withheld.
    """
    illness = SicknessEpisode(
        "june", date(2026, 6, 1), date(2026, 6, 30), inps_base=base
    )
    state = PeriodState.zero()
    for month in range(1, 12):
        events = (illness,) if month == 6 else ()
        result = _run(PayrollRun.regular(2026, month), state, *events)
        state = result.closing_state
        if month == 6:
            assert _sum(result, "_evt0_inps") == Decimal(inps)
            assert _sum(result, "_evt0_intg") == Decimal(top_up)
    thirteenth = _run(PayrollRun.thirteenth(2026, 12), state)

    assert thirteenth.period_gross == _PAY
    assert _sum(thirteenth, "insurer_ratei") == Decimal(withheld)
