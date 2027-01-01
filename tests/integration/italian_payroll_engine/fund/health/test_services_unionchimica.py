"""Hand oracle: ENFEA and ENFEA Salute of the Chimica PMI (Unionchimica Confapi).

Renewal of 8 March 2019, punto 11 (PDF pp. 8-9).  June 2026, level B.

- ENFEA: 18 + 6 + 28 + 8 + 12 = 72 EUR a year, 6.00 a month; 60 (5.00)
  with an RLS; a part-timer up to 20 hours pays 3 instead of 6 to the Fondo
  Sviluppo, 5.75 (4.75 with an RLS).
- ENFEA Salute: 120 EUR a year, 10.00 a month, 1.00 of INPS solidarity;
  permanent workers, apprentices, fixed terms of at least six months.
- A firm outside ENFEA or ENFEA Salute, "anche ad uno solo", owes 25 EUR a
  month on 13 months, proportional to the hours (12.50 at 20 of 40), once.

Also the other two CCNLs whose element stands for several funds, on the
partial adherence: Studi professionali (CADIPROF paid, EBIPRO not: 43 EUR
once) and Industria alimentare (FASA paid, the other three not: 20 EUR once).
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
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.results import AccountKind

_HIRED = date(2026, 1, 1)
_TERM_START = date(2026, 3, 1)
_CCNL = "chimica-affini-pmi-unionchimica"


def _run(
    funds: frozenset[str] | None,
    *,
    ccnl: str = _CCNL,
    level: str = "B",
    hours: int | None = None,
    thirteenth: bool = False,
    term_end: date | None = None,
) -> PeriodResult:
    contract = (
        Permanent()
        if term_end is None
        else FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(2026, 12)
            if thirteenth
            else PayrollRun.regular(2026, 6),
            payment_date=date(2026, 12, 15) if thirteenth else date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=contract,
                employment_period=EmploymentPeriod(
                    _HIRED if term_end is None else _TERM_START, term_end
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                category=WorkerCategory.OPERAIO,
                weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=None
                if hours is None
                else WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(30),
                contractual_funds=funds,
                subsector="carni" if ccnl == "alimentari-federalimentare" else None,
            ),
        )
    )


def _employer(result: PeriodResult) -> list[Decimal]:
    return [
        e.amount
        for e in result.ledger_entries
        if e.account is AccountKind.BILATERAL_FUND_EMPLOYER
    ]


def _elements(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if "_element_" in i.item_id]


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("enfea", "hours", "share"),
    [
        ("enfea", None, "6.00"),
        ("enfea_rls", None, "5.00"),
        ("enfea", 20, "5.75"),
        ("enfea_rls", 20, "4.75"),
        ("enfea", 21, "6.00"),
    ],
)
def test_a_firm_in_both_bodies(enfea: str, hours: int | None, share: str) -> None:
    """ENFEA by RLS and hours, ENFEA Salute 10; no element."""
    result = _run(frozenset({enfea, "enfea_salute"}), hours=hours)

    assert _employer(result) == [Decimal(share), Decimal("10.00")]
    assert _elements(result) == []


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    "funds",
    [
        frozenset(),
        frozenset({"enfea"}),
        frozenset({"enfea_rls"}),
        frozenset({"enfea_salute"}),
    ],
    ids=["neither", "enfea-only", "enfea-rls-only", "salute-only"],
)
def test_a_firm_outside_either_body_owes_one_element(funds: frozenset[str]) -> None:
    """Owed "anche in caso di mancata adesione anche ad uno solo degli Enti"."""
    assert _elements(_run(funds)) == [Decimal("25.00")]


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_the_element_on_the_thirteenth_and_by_the_hours() -> None:
    """13 mensilità; proportional to the hours of a part-timer."""
    assert _elements(_run(frozenset(), thirteenth=True)) == [Decimal("25.00")]
    assert _elements(_run(frozenset(), hours=20)) == [Decimal("12.50")]


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_a_short_fixed_term_is_outside_enfea_salute() -> None:
    """March to July, under six months: ENFEA alone, no element."""
    result = _run(frozenset({"enfea"}), term_end=date(2026, 7, 31))

    assert _employer(result) == [Decimal("6.00")]
    assert _elements(result) == []


def test_the_studi_element_when_ebipro_alone_is_not_paid() -> None:
    """CADIPROF paid, EBIPRO not: the 43 EUR of the bilateral system once."""
    result = _run(
        frozenset({"cadiprof"}), ccnl="studi-professionali-confprofessioni", level="4"
    )

    assert _elements(result) == [Decimal("43.00")]


def test_the_alimentari_element_is_owed_once() -> None:
    """FASA paid, the three funds it stands for not: one EDR of 20 EUR."""
    result = _run(frozenset({"fasa"}), ccnl="alimentari-federalimentare", level="5")

    assert _elements(result) == [Decimal("20.00")]
