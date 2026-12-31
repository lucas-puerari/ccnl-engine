"""Commercio, Sanimpresa: the health quota of the work in Lazio.

Fondo Est circular 1/25 (10 April 2025), allegato: "Ccnl Terziario,
Distribuzione e Servizi - codice Cnel H011 dal 01.04.2025 [...] € 13 a carico
dell'azienda e € 2 euro a carico del lavoratore (part time e full time) € 14 €
€ 29", the Sanimpresa quota on top of Fondo Est, 14 from 1 January 2025
under the Lazio integrativo of 9 December 2024.  Art. 108 of the 2026 text
(PDF p. 105): the employer that omits it pays "un elemento distinto della
retribuzione non assorbibile di importo pari ad un dodicesimo della quota
annua dovuta dall'azienda a Sanimpresa incrementato di euro 5,00 da
corrispondere per quattordici mensilità": 14 + 5 = 19.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.fund.health.default.policies import PROVINCE_UNSTATED
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2024, 1, 1)
_FUNDS = frozenset({"ebt", "fondo_est"})


def _run(
    province: str | None, funds: frozenset[str], run: PayrollRun | None = None
) -> PeriodResult:
    period = PayrollRun.regular(2026, 3) if run is None else run
    paid = date(2026, 3, 27) if run is None else date(2026, 12, 15)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=period,
            payment_date=paid,
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
            facts=PeriodFacts(work_province=province),
        )
    )


def _sanimpresa(result: PeriodResult) -> dict[str, Decimal]:
    return {
        e.entry_id.removeprefix("allowance_").split("_2026-")[0]
        + e.entry_id.rsplit("regular", 1)[1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.removeprefix("allowance_").startswith("sanimpresa")
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("province", "funds", "expected"),
    [
        (
            "IT-RM",
            _FUNDS | {"sanimpresa"},
            {
                "sanimpresa_er": Decimal("14.00"),
                "sanimpresa_solidarity": Decimal("1.40"),
            },
        ),
        ("IT-LT", _FUNDS, {"sanimpresa_element": Decimal("19.00")}),
        ("IT-MI", _FUNDS | {"sanimpresa"}, {}),
    ],
    ids=["rome_paid", "latina_omitted", "milan"],
)
def test_the_quota_of_the_work_in_lazio(
    province: str, funds: frozenset[str], expected: dict[str, Decimal]
) -> None:
    """14 EUR and 10% solidarity in Lazio, else the 19 EUR element; none outside."""
    assert _sanimpresa(_run(province, funds)) == expected


@pytest.mark.census("commercio-confcommercio")
def test_the_element_is_paid_on_the_extra_months() -> None:
    """Art. 108: 'per quattordici mensilità': the thirteenth carries it too."""
    entries = _run("IT-RM", _FUNDS, PayrollRun.thirteenth(2026, 12)).ledger_entries
    element = [
        e.amount
        for e in entries
        if e.entry_id.removeprefix("allowance_").startswith("sanimpresa")
    ]

    assert element == [Decimal("19.00")]


@pytest.mark.census("commercio-confcommercio")
def test_an_unstated_province_posts_nothing_with_a_notice() -> None:
    """The quota is not posted, and a non-blocking notice asks the province."""
    result = _run(None, _FUNDS)

    assert _sanimpresa(result) == {}
    notice = next(i for i in result.issues if i.code == PROVINCE_UNSTATED)
    assert notice.blocks is False
    assert notice.fact == "work_province"
