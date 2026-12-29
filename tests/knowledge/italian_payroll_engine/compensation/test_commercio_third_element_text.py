"""The terzi elementi of Commercio, arts. 210, 218 and 219 (2026 text).

Art. 210 (PDF p. 225): the normale retribuzione is the paga base, the
contingenza ("Quadri 540,37 [...] IV 524,22 [...] VII 517,51") and "terzi
elementi nazionali o provinciali ove esistenti"; art. 218: the provincial
terzi elementi in force on 30 June 1973 stay frozen; art. 219 (PDF p. 230):
"per i dipendenti di aziende operanti in provincie nelle quali non sono in
atto terzi elementi retributivi provinciali comunque denominati, siano
corrisposte a titolo di terzo elemento Euro 2,07 mensili".  The frozen
provincial amounts are not in the text: where one is in force the caller
states it (EmployerProfile.provincial_pay_element) and posts it.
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
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _allowances(
    level: str, provincial: bool | None
) -> tuple[dict[str, Decimal], list[str]]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=frozenset({"fondo_est"}),
                provincial_pay_element=provincial,
            ),
        )
    )
    amounts = {
        e.entry_id.removeprefix("allowance_").removesuffix("_2026-06-regular"): e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("allowance_")
    }
    return amounts, [i.code for i in result.issues]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "contingenza"),
    [("Q", "540.37"), ("4", "524.22"), ("7", "517.51")],
)
def test_the_national_element_where_no_provincial_one_is_in_force(
    level: str, contingenza: str
) -> None:
    """Art. 219: 2.07 a month at every level, beside the art. 210 contingenza."""
    amounts, _ = _allowances(level, provincial=False)

    assert amounts["CONTINGENZA_EDR"] == Decimal(contingenza)
    assert amounts["TERZO_ELEMENTO_NAZIONALE"] == Decimal("2.07")


@pytest.mark.census("commercio-confcommercio")
def test_a_provincial_element_replaces_it() -> None:
    """Art. 218: a frozen provincial element in force; the national one is not due."""
    amounts, issues = _allowances("4", provincial=True)

    assert "TERZO_ELEMENTO_NAZIONALE" not in amounts
    assert "provincial_pay_element_unknown" not in issues


@pytest.mark.census("commercio-confcommercio")
def test_an_unknown_province_leaves_it_out_and_says_so() -> None:
    """Not stated: the element is left out with a missing fact."""
    amounts, issues = _allowances("4", provincial=None)

    assert "TERZO_ELEMENTO_NAZIONALE" not in amounts
    assert "provincial_pay_element_unknown" in issues
