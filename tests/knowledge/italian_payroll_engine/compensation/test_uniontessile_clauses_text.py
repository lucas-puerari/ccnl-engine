"""Tessile PMI: CCNL of 7 October 2013 and renewal of 24 January 2020.

PDF pages: the 2013 text for art. 50, the 2020 agreement for artt. 12 bis and
12 ter.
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-pmi-uniontessile")

_CCNL = "tessile-pmi-uniontessile"


def _run(
    level: str,
    hired: date,
    *,
    month: int = 3,
    subsector: str | None = None,
    premium: bool = False,
    superminimo: bool = False,
) -> PeriodResult:
    return regular_period(
        month=month,
        employment=Employment(
            ccnl_id=_CCNL,
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            individual_elements=(
                (IndividualElement("superminimo", Decimal(100), absorbable=False),)
                if superminimo
                else ()
            ),
        ),
        employer=EmployerProfile(
            headcount=Headcount(50),
            subsector=subsector,
            second_level_premium=premium,
        ),
    )


@pytest.mark.parametrize(
    ("subsector", "level", "hired", "paid"),
    [
        (None, "8", date(2001, 1, 1), "51.65"),
        ("calzature", "6", date(2016, 1, 1), "39.76"),
        ("calzature", "6", date(2001, 1, 1), "49.70"),
        ("pelli_cuoio", "4s", date(2001, 1, 1), "34.60"),
        ("penne", "4s", date(2001, 1, 1), "39.45"),
        ("occhiali", "4s", date(2001, 1, 1), "41.30"),
        ("giocattoli", "7", date(2001, 1, 1), "64.30"),
    ],
    ids=[
        "tessile",
        "calzature-ten-years",
        "calzature-fifth",
        "pelli-cuoio",
        "penne",
        "occhiali",
        "giocattoli",
    ],
)
def test_the_increments_of_each_sector(
    subsector: str | None, level: str, hired: date, paid: str
) -> None:
    """Art. 50 (pp. 64-68): biennial increments, each sector its own.

    Tessile 4 x 12.9114 = 51.65; calzature 4 x 9.94 = 39.76 and the fifth,
    four years later, 49.70; pelli e cuoio 4 x 8.65 = 34.60; penne 5 x 7.89 =
    39.45; occhiali 5 x 8.26 = 41.30; giocattoli 5 x 12.86 = 64.30.
    """
    result = _run(level, hired, subsector=subsector)

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("seniority")
    ] == [Decimal(paid)]


def _june(
    hired: date, *, premium: bool = False, superminimo: bool = False
) -> list[Decimal]:
    result = _run("5", hired, month=6, premium=premium, superminimo=superminimo)
    return [i.amount for i in result.pay_items if "_evt" in i.item_id]


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2020, 1, 1), ["240", "110"]),
        (date(2025, 7, 1), ["120.00", "110"]),
    ],
    ids=["full-year", "hired-in-july"],
)
def test_the_guarantee_element_of_june(hired: date, paid: list[str]) -> None:
    """Art. 12 bis (p. 12): 240 for the year before, in twelfths: 6/12 = 120."""
    assert _june(hired) == [Decimal(amount) for amount in paid]


def test_the_june_indemnity_counts_the_months_of_the_year() -> None:
    """Art. 12 ter (p. 12): hired 10 March 2026, 110 x 10/12 = 91.67."""
    assert _june(date(2026, 3, 10)) == [Decimal("91.67")]


def test_a_company_agreement_closes_the_guarantee_element() -> None:
    """Art. 12 bis (p. 12): only for firms without company bargaining."""
    assert Decimal(240) not in _june(date(2020, 1, 1), premium=True)


def test_individual_pay_closes_the_guarantee_element_alone() -> None:
    """Art. 12 bis (p. 12): nothing beyond the CCNL, or no guarantee element."""
    assert _june(date(2020, 1, 1), superminimo=True) == [Decimal(110)]


@pytest.mark.parametrize(
    ("paid", "expected", "notice"),
    [
        ("0", ["110.00"], False),
        ("40.25", ["69.75"], False),
        ("110", [], False),
        ("111", [], False),
        (None, ["110.00"], True),
    ],
    ids=["unrelated-premium", "top-up", "at-limit", "above-limit", "unstated"],
)
def test_june_indemnity_offsets_only_the_art_12_c_payment(
    paid: str | None, expected: list[str], notice: bool
) -> None:
    """Art. 12 ter p. 12: 110 less 40.25 is 69.75, independent of the EGR."""
    hired = date(2020, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="5",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=True
            ),
            facts=PeriodFacts(
                qualifying_second_level_paid=None if paid is None else Decimal(paid)
            ),
        ),
    )
    assert [i.amount for i in result.pay_items if "_evt" in i.item_id] == list(
        map(Decimal, expected)
    )
    assert [
        i.blocks
        for i in result.issues
        if i.code == "equalisation_qualifying_pay_unstated"
    ] == ([False] if notice else [])
