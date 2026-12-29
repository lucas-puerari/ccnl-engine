"""DMO art. 4 cc. 6-9, the indennità di vacanza contrattuale (PDF p. 11).

C. 6: "dopo un periodo di sei mesi dalla data di scadenza del CCNL [...] sarà
corrisposto ai lavoratori dipendenti un elemento provvisorio della
retribuzione".  The CCNL is in force "fino a tutto il 31 marzo 2027" (PDF
p. 66), so the runs from 1 October 2027 say that it may be due.
"""

from __future__ import annotations

from datetime import date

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
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(("month", "marked"), [(9, False), (10, True)])
def test_the_vacancy_allowance_is_marked_from_october_2027(
    month: int, *, marked: bool
) -> None:
    """The limitation of art. 4 is in the runs from 1 October 2027 only."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, month),
            payment_date=date(2027, month, 27),
            employment=Employment(
                ccnl_id="dmo-federdistribuzione",
                level_code="IV",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )

    assert ("vacancy_allowance_2027" in repr(result)) is marked
