"""2008 art. 39(2), PDF p. 30: service-caused illness keeps base pay.

Sequence art. 2 PDF p. 4 grants the legal protection but reserves all pay
exclusively to the sequence. From January 2027 its entry tabellare is
EUR 3,076.87 per month, 2025-2027 Table B2 PDF p. 22. After nine
months of recognized service illness it remains EUR 3,076.87. There is
no university-area accessory pay to restore; statutory first-ten-day
accessory reduction under art. 71 D.L. 112/2008 has a EUR 0 base here.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_recognized_service_illness_retains_sequence_base() -> None:
    """The caller certifies service cause; no accessory premium is added.

    3,076.87 x .80 x .025 = 61.54, leaving 3,015.33 paid gross.
    """
    hired = date(2026, 2, 25)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 3),
            payment_date=date(2027, 3, 27),
            employment=Employment(
                ccnl_id="universita-tecnologi-aran",
                level_code="TECNOLOGO",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                events=(
                    SicknessEpisode(
                        "recognized",
                        date(2026, 6, 1),
                        date(2027, 3, 30),
                        service_cause=True,
                    ),
                )
            ),
        )
    )
    assert result.paid_gross == Decimal("3015.33")
