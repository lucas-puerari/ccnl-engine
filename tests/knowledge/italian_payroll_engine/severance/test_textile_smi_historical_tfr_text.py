"""Signed 2022 PDF pp. 171-172, 215 and art. 78 p. 88: historic TFR.

The employer's 31 December 2025 balance includes the 1982-1988 tranches;
no 2026 run accrues them again. At level 3 (EUR 1,853.17 monthly),
8.32/30 = EUR 513.95 per historical year; cotton assistants' 11.10/30
is EUR 685.67 per year, EUR 57.14 per twelfth. Silk's 18/30 is EUR
1,111.90 per year. Annex F note 2 says every operaio reaches 30/30
from 1 January 1989. On the worker-favourable reading this includes the
silk superspecialist: EUR 1,853.17 rather than EUR 1,111.90 for a
post-1988 year, a difference of EUR 741.27 on this illustrative pay.
The employer, not the 2026 run, certifies historical accrued balances.
January termination pay includes EUR 1,853.17 salary, EUR 31 seniority,
EUR 157.01 thirteenth and EUR 145.22 leave: EUR 2,186.40 / 13.5
less 0.5% of the EUR 2,186 IVS base (EUR 10.93) = EUR 151.03.
The January statutory revaluation rate is 0.3625%, less 17% tax:
EUR 513.95 gives EUR 1.55, EUR 685.67 gives EUR 2.07 and
EUR 1,111.90 gives EUR 3.35. Fund + 151.03 + revaluation is paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    TfrFundBalance,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("fund", "role", "revaluation", "payout"),
    [
        pytest.param(
            "513.95",
            "worker",
            "1.55",
            "666.53",
            id="termination_tfr_pre_1989_worker_tranches",
        ),
        pytest.param(
            "685.67",
            "cotton_spinning_assistant",
            "2.07",
            "838.77",
            id="termination_tfr_cotton_spinning_assistants_1982",
        ),
        pytest.param(
            "1111.90",
            "silk_finishing_superspecialist",
            "3.35",
            "1266.28",
            id="termination_tfr_silk_finishing_superspecialists",
        ),
    ],
)
def test_historical_tranche_in_employer_fund_is_paid_once(
    fund: str, role: str, revaluation: str, payout: str
) -> None:
    """The opening fund is paid alongside, not replaced by, the current quota."""
    ended = date(2026, 1, 31)
    balance = Decimal(fund)
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        roles=frozenset() if role == "worker" else frozenset({role}),
        seniority=new_hire(1985),
        employment_period=EmploymentPeriod(
            date(1985, 1, 1), ended, TerminationCause.RESIGNATION, False
        ),
        tfr_fund=TfrFundBalance(2025, balance, Decimal(0), Decimal(0)),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=employment,
        year=2026,
        month=1,
        events=(TerminationTFREvent(ended),),
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "termination_tfr"
        and d.reason_code in {"tfr_due", "revaluation_pending"}
    )
    assert decision.amount == Decimal(payout)
    assert decision.inputs["fund"] == balance
    assert decision.inputs["run_quota"] == Decimal("151.03")
    assert decision.inputs["revaluation"] == Decimal(revaluation)
