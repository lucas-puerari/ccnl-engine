"""Commercio Confcommercio arts. 58-60, the apprentice's funds and past service.

Art. 60 (2026 text, PDF p. 77): "Il periodo di apprendistato effettuato
presso altre aziende [...] sarà computato presso il nuovo datore", with
the same activities and no gap above a year.  The employer states it in
``Apprentice.months_elapsed``: an apprentice to level IV hired on 1 January
2026 after 13 months elsewhere is in month 18 in June, the second half of
art. 54, one level below (V); without the earlier months, two below (VI).
Art. 59 lets the apprentice train through For.Te, with no amount in the
pay; art. 58 sets the Fon.Te rate.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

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
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from decimal import Decimal

_HIRED = date(2026, 1, 1)


def _earnings(contract: Apprentice | Permanent, level: str) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code=level,
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (amount,) = [
        e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("cash_earnings")
    ]
    return amount


@pytest.mark.census("commercio-confcommercio")
def test_the_months_elsewhere_count_for_the_level() -> None:
    """Month 18 with the 13 months elsewhere: paid at V, not VI."""
    track = "livelli_2_5"
    with_past = _earnings(Apprentice(months_elapsed=13 + 5, track=track), "4")
    without = _earnings(Apprentice(months_elapsed=5, track=track), "4")

    assert with_past == _earnings(Permanent(), "5")
    assert without == _earnings(Permanent(), "6")
    assert with_past > without
