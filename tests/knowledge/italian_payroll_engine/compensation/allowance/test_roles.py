"""Area Sanità: the posizione of the incarico and the esclusività by roles and years.

Art. 14 CCNL 27.2.2026: the parte fissa of the incarico professionale is
6.798 a year over 13, 65% for a non-exclusive rapporto; art. 64 CCNL
23.1.2024: the esclusività is 3.199,37 up to 5 years as dirigente, 12.913,35
from 5 to 15, 17.599,13 over 15, 23.461,08 for a direttore di struttura
complessa; none for a non-exclusive rapporto.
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


def _allowances(hired: date, roles: frozenset[str]) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="dirigenza-sanitaria-medico-veterinaria-aran",
                level_code="DIRIGENTE",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
        )
    )
    return {
        i.item_id.removeprefix("allowance_").split("_2026")[0].lower(): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("allowance_POSIZIONE", "allowance_ESCLUSIVITA"))
    }


@pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran")
@pytest.mark.parametrize(
    ("hired", "roles", "expected"),
    [
        (
            date(2023, 1, 1),
            {"incarico_professionale"},
            {
                "posizione_fissa_professionale": "522.92",
                "esclusivita_fino_5_anni": "246.11",
            },
        ),
        (
            date(2016, 1, 1),
            {"incarico_professionale"},
            {
                "posizione_fissa_professionale": "522.92",
                "esclusivita_5_15_anni": "993.33",
            },
        ),
        (
            date(2006, 1, 1),
            {"incarico_professionale", "rapporto_non_esclusivo"},
            {"posizione_fissa_professionale_non_esclusivo": "339.90"},
        ),
        (
            date(2006, 1, 1),
            {"incarico_sc_medica", "direttore_sc"},
            {
                "posizione_fissa_sc_medica": "1562.46",
                "esclusivita_struttura_complessa": "1804.70",
            },
        ),
    ],
)
def test_the_incarico_and_the_years_set_the_amounts(
    hired: date, roles: set[str], expected: dict[str, str]
) -> None:
    """Each worker takes the posizione of the incarico and one esclusività."""
    paid = _allowances(hired, frozenset(roles))
    assert paid == {code: Decimal(amount) for code, amount in expected.items()}
