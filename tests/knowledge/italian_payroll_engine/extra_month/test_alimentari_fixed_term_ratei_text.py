"""Alimentari Art. 18 (source 11792ad3, p. 43): extra months in 365ths.

March 2026 level 3: minima 1566.16 (p. 116), contingenza 522.32 and EDR
10.33 (p. 121), IAR 85.41 (p. 118). Ten days earn respectively 42.91,
14.31, 0.28 and 2.34, or 59.84 for the thirteenth. The fourteenth drops
the EDR: 59.56. Art. 54 p. 123 instead gives an open-ended hire no rateo
for a fraction of at most 15 days.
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
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("contract", "ratei"),
    [
        (FixedTerm(renewals=0, term_ends_on=date(2026, 3, 27)), ("59.84", "59.56")),
        (Permanent(), ()),
    ],
    ids=["fixed-term", "permanent"],
)
def test_settlement_of_ten_service_days(
    contract: FixedTerm | Permanent, ratei: tuple[str, ...]
) -> None:
    """The hire on 18 March leaves on the 27th: ten calendar days inclusive."""
    hired, end = date(2026, 3, 18), date(2026, 3, 27)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=end,
            employment=Employment(
                ccnl_id="alimentari-federalimentare",
                level_code="3",
                category=WorkerCategory.OPERAIO,
                contract_type=contract,
                employment_period=EmploymentPeriod(hired, end),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector="carni"),
        )
    )
    assert tuple(
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("extra_month_")
    ) == tuple(map(Decimal, ratei))
