"""Ristorazione collettiva: the pay tables of the 2024 renewal and its increase.

Renewal of 5 June 2024, art. 161 (p. 16): "Per le aziende di cui all'art. 1
comma 1 paragrafo II, le Parti stabiliscono incrementi [...]" in June 2024,
September 2025, September 2026, June 2027 and December 2027; the totals with
the contingenza of art. 163 are in the accordo integrativo of 26 June 2024
(pp. 3-4).

The 5% tax of L. 199/2025 art. 1 c. 7 takes the minimo less the one before the
renewal, 1,562.69 at level 4: 1,652.69 in March 2026, 90.00 and 4.50; 1,692.69
in September, 130.00 and 6.50.

Art. 13 c. 10 (p. 7): with no agreement on the premio di risultato 140 EUR at
level 4 with the pay of November 2027, "in proporzione alle giornate di
effettiva prestazione lavorativa" of 2026 (c. 5 of the 2018 text): 73 days
without pay leave 292 / 365, 112.00; c. 11: 140 EUR of welfare at any level.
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import history, regular_period

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

_PRIOR = PriorYearTaxFacts(employment_income=Decimal(25_000))
_HIRED = date(2025, 1, 1)
_LEVELS = ("Qa", "Qb", "1", "2", "3", "4", "5", "6s", "6", "7")


@pytest.mark.parametrize(
    ("first", "totals"),
    [
        (
            date(2024, 6, 1),
            (
                "2331.41 2152.82 2000.05 1821.48 1713.55 "
                "1612.69 1507.63 1446.72 1425.05 1330.48"
            ),
        ),
        (
            date(2025, 9, 1),
            (
                "2397.19 2212.22 2053.87 1868.92 1757.14 "
                "1652.69 1543.86 1480.77 1458.31 1360.34"
            ),
        ),
        (
            date(2026, 9, 1),
            (
                "2462.96 2271.61 2107.68 1916.35 1800.73 "
                "1692.69 1580.09 1514.83 1491.57 1390.20"
            ),
        ),
        (
            date(2027, 6, 1),
            (
                "2512.30 2316.16 2148.04 1951.92 1833.42 "
                "1722.69 1607.26 1540.37 1516.52 1412.59"
            ),
        ),
        (
            date(2027, 12, 1),
            (
                "2578.07 2375.56 2201.85 1999.36 1877.00 "
                "1762.69 1643.50 1574.42 1549.78 1442.45"
            ),
        ),
    ],
    ids=["june-2024", "sept-2025", "sept-2026", "june-2027", "dec-2027"],
)
def test_the_tables_of_paragraph_two(first: date, totals: str) -> None:
    """Paga base and contingenza, the ten levels, from the printed month."""
    levels = {level.code: level.base_salary for level in load_ccnl(CATERING).levels}
    periods = [levels[code].period_at(first) for code in _LEVELS]
    assert [p.valid_from for p in periods if p is not None] == [first] * 10
    assert [levels[code].value_at(first) for code in _LEVELS] == [
        Decimal(total) for total in totals.split()
    ]


@pytest.mark.parametrize(
    ("month", "increment", "tax"),
    [(3, "90.00", "4.50"), (9, "130.00", "6.50")],
    ids=["march", "september"],
)
def test_the_increase_is_taxed_at_five_per_cent(
    month: int, increment: str, tax: str
) -> None:
    """The minimo of the month less the one before June 2024."""
    employment = Employment(
        contract_type=Permanent(),
        ccnl_id=CATERING,
        level_code="4",
        seniority=new_hire(),
        sector=EmploymentSector.PRIVATE,
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        roles=frozenset(),
    )
    result = regular_period(
        month=month,
        employment=employment,
        opening_state=history(employment, month, prior_year=_PRIOR),
        prior_year=_PRIOR,
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "rinnovo_substitute_tax"
        and d.inputs.get("paid_in") == "minimum"
    )
    assert decision.inputs["increment"] == Decimal(increment)
    assert decision.amount == Decimal(tax)


@pytest.mark.parametrize(
    ("level", "unpaid_days", "options", "due"),
    [
        ("4", 0, {}, {"cash": "140.00"}),
        ("4", 73, {}, {"cash": "112.00"}),
        ("2", 0, {"guarantee_element": "welfare"}, {"ncb": "140.00"}),
        ("4", 0, {"guarantee_element": "not_due"}, {}),
        ("4", 0, {"seasonal_business": "seasonal"}, {}),
    ],
    ids=["cash", "unpaid-days", "welfare", "no-platform", "seasonal-business"],
)
def test_the_guarantee_element_of_november_2027(
    level: str, unpaid_days: int, options: dict[str, str], due: dict[str, str]
) -> None:
    """In cash by the days of 2026, in welfare, or not owed."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 11),
            payment_date=date(2027, 11, 27),
            prior_year=PriorYearTaxFacts(
                unpaid_absence_days=unpaid_days, pay_above_ccnl=Decimal(0)
            ),
            employment=Employment(
                ccnl_id=CATERING,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=frozenset({"ebt", "fondo_est"}),
                second_level_premium=False,
                second_level_elements=(),
                options=options,
            ),
        )
    )
    paid = {
        e.entry_id.removesuffix("_2027-11-regular_evt0"): e.amount
        for e in result.ledger_entries
        if e.entry_id.endswith("_evt0")
    }
    assert paid == {account: Decimal(value) for account, value in due.items()}
