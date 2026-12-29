"""Tessile: the quotas of the thirteenth in the INPS maternity indemnity.

CCNL of 31 January 2022, arts. 95, 102 and 112, nota a verbale n. 1 (PDF pp.
99, 103 and 108), repeated by the renewal of 11 November 2024 (PDF p. 34): "Il
trattamento integrativo, di cui al 1° comma del presente articolo, non è
comprensivo delle quote afferenti la tredicesima mensilità e le retribuzioni
differite ad essa equiparate che sono invece a carico dell'INPS".  Art. 93 (PDF
p. 97) counts the leave in the thirteenth.

Level 4, hired on 1 January 2026, 1,938.95 a month, on leave from 1 July to 10
December.  INPS pays 80% of a thirtieth and of a 360th of the month a day:

- 31 days: 1,736.44, a thirteenth of it, 133.57, for the thirteenth;
  1,938.95 - (1,736.44 - 133.57) / 0.9051 = 168.02;
- 30 days: 1,680.42, of which 129.26; 1,938.95 - 1,551.16 / 0.9051 = 225.15.

The thirteenth is 1,938.95 less 3 x 133.57 (July, August, October) and
2 x 129.26 (September, November): 659.23.  December has no top-up and nothing is
withheld for it.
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
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    Weekday,
)

_LEAVE = MaternityLeaveEvent(date(2026, 7, 1), date(2026, 12, 10))


def _run(
    run: PayrollRun, state: PeriodState, *leave: MaternityLeaveEvent
) -> PeriodResult:
    hired = date(2026, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 20),
            opening_state=state,
            employment=Employment(
                ccnl_id="tessile-smi",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_rest_day=Weekday.SUNDAY,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005", events=leave),
        )
    )


def _amounts(result: PeriodResult, suffix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.endswith(suffix)]


@pytest.mark.census("tessile-smi")
def test_the_quotas_wait_for_the_thirteenth() -> None:
    """Out of the top-up of five months, then withheld once."""
    state = PeriodState.zero()
    top_ups = []
    for month in range(1, 12):
        events = (_LEAVE,) if month >= 7 else ()
        result = _run(PayrollRun.regular(2026, month), state, *events)
        state = result.closing_state
        top_ups += _amounts(result, "_evt0_intg")

    assert top_ups == [
        Decimal(x) for x in ("168.02", "168.02", "225.15", "168.02", "225.15")
    ]
    thirteenth = _run(PayrollRun.thirteenth(2026, 12), state)
    assert thirteenth.period_gross == Decimal("1938.95")
    assert [
        i.amount for i in thirteenth.pay_items if i.item_id.startswith("insurer_ratei")
    ] == [Decimal("659.23")]
    december = _run(PayrollRun.regular(2026, 12), thirteenth.closing_state, _LEAVE)
    assert not _amounts(december, "_evt0_intg")
    assert not [i for i in december.pay_items if "insurer_ratei" in i.item_id]
