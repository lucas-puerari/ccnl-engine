"""Confesercenti art. 99 (text of 2026, pp. 67-68): the hours changed in the year.

"In caso di trasformazione del rapporto nel corso dell'anno, l'importo della 13a
e della 14a mensilità è determinato per dodicesimi, riproporzionando ciascuno di
essi sulla base dei criteri previsti dal precedente art. 88.  Ogni dodicesimo è
calcolato sulla base della retribuzione di fatto [...] spettante all'atto della
corresponsione."

Level IV, 1,823.00 a month, whole time to 31 December 2025 and 20 of 40 hours
from 1 January 2026.  The 14th of June 2026 has six whole twelfths and six of
half: 9 / 12 of 1,257.46, 524.22 and 41.32, that is 943.10 + 393.17 + 30.99 =
1,367.26.  At half time in the whole window: 911.50.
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
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    ExtraMonthKind,
    ImportedRatei,
    NoPensionFund,
    OpeningBalances,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

pytestmark = pytest.mark.census("terziario-confesercenti")

_HIRED = date(2020, 1, 1)


@pytest.mark.parametrize(
    ("weighted", "paid"),
    [(6, "1367.26"), (3, "911.50")],
    ids=["whole-time-before", "half-time-before"],
)
def test_the_fourteenth_of_hours_changed_in_the_year(weighted: int, paid: str) -> None:
    """Six twelfths to December at the hours they matured at, six of half."""
    engine = PayrollEngine.bundled()
    ratei = ImportedRatei(
        ExtraMonthKind.FOURTEENTH,
        2026,
        date(2025, 12, 31),
        Decimal(6),
        weighted=Decimal(weighted),
    )
    opening = OpeningBalances(
        tax_year=2026,
        payments=(),
        inps_bases=(),
        recoveries=(),
        surtax_obligations=(),
        extra_month_windows=(ratei,),
    )
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.fourteenth(2026, 6),
            payment_date=date(2026, 6, 27),
            opening_state=engine.import_opening_balances(opening),
            employment=Employment(
                ccnl_id="terziario-confesercenti",
                level_code="IV",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )

    assert result.period_gross == Decimal(paid)
