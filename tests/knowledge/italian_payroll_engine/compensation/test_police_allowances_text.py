"""Monthly allowances of the civil police, from the decrees of each triennium.

Agente with less than 17 years of service: no functional seniority allowance.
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
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")
_HIRED = date(2020, 1, 1)


def _run(
    run: PayrollRun,
    level: str = "AGENTE",
    *roles: str,
    since: date = _HIRED,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 23),
            employment=Employment(
                ccnl_id="forze-polizia-ordinamento-civile",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(since),
                seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(roles),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )


@pytest.mark.parametrize(
    ("year", "level", "since", "gross"),
    [
        pytest.param(2026, "AGENTE", _HIRED, "2419.05", id="agente-2026"),
        pytest.param(2027, "AGENTE", _HIRED, "2468.60", id="agente-2027"),
        pytest.param(2026, "AGENTE", date(2006, 1, 1), "2540.58", id="agente-20-years"),
    ],
)
def test_the_pensionable_allowance_is_paid_every_month(
    year: int, level: str, since: date, gross: str
) -> None:
    """D.P.R. 226/2026 art. 4 pp. 30-31: 617.52 from 2026 and 648.56 from 2027.

    1,801.53 + 617.52 = 2,419.05; 1,820.04 + 648.56 = 2,468.60; with the
    functional seniority allowance of 17 years 2,419.05 + 121.53 = 2,540.58.
    """
    result = _run(PayrollRun.regular(year, 9), level, since=since)
    assert result.period_gross == Decimal(gross)


def test_the_thirteenth_month_holds_the_pensionable_allowance() -> None:
    """L. 34/1984 art. 3: "va corrisposta anche sulla tredicesima mensilità".

    D.P.R. 226/2026 art. 3 c. 1 p. 30: the new stipends have effect on the
    thirteenth.  A whole year of service: 1,801.53 + 617.52 = 2,419.05.
    """
    result = _run(PayrollRun.thirteenth(2026, 12))
    assert result.period_gross == Decimal("2419.05")


def test_the_allowance_is_out_of_the_end_of_service_base() -> None:
    """D.P.R. 226/2026 art. 3 gives the effect on the buonuscita to stipends.

    Declared reading: the base is the stipend alone, 1,801.53 / 13.5 = 133.45.
    """
    result = _run(PayrollRun.regular(2026, 9))
    (accrual,) = (i for i in result.pay_items if i.item_id.startswith("tfr_"))
    assert accrual.amount == Decimal("133.45")
