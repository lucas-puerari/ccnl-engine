"""Research bodies: 2025-2027 art. 12, table C4 p. 25, art. 14, table C5 p. 26.

The C4 amounts are annual for twelve months, with a thirteenth in addition.
The entity allowance's C5 increments are annual, not monthly. Article 44
of the 1994-1997 agreement (2017 collection p. 101) preserves the personal
pre-1996 differential and pays the annual part in June, with a separate
monthly component. Article 143 of the 2019-2021 agreement p. 170 leaves
agency workers' performance allowance to integrative bargaining.
"""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("enti-ricerca-aran")


def _run_2027(level: str, month: int, hired: date, *events: BonusEvent) -> PeriodResult:
    """Run the 2027 competence with its own 2027 payment date.

    Returns:
        The calculated month.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, month),
            payment_date=date(2027, month, 27),
            employment=Employment(
                ccnl_id="enti-ricerca-aran",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


# Table C4, p. 25, in the order of service bands 0, 3, 8, 13, 17, 22, 30.
_C4 = {
    "I": (
        (
            "56695.61",
            "62390.14",
            "68340.38",
            "74228.10",
            "85012.12",
            "93157.43",
            "103707.90",
        ),
        (
            "57647.93",
            "63438.22",
            "69488.42",
            "75475.14",
            "86440.24",
            "94722.35",
            "105450.06",
        ),
    ),
    "II": (
        (
            "43952.37",
            "48011.83",
            "52223.90",
            "56442.65",
            "63551.04",
            "69416.61",
            "76933.97",
        ),
        (
            "44690.73",
            "48818.35",
            "53101.22",
            "57390.77",
            "64618.56",
            "70582.77",
            "78226.37",
        ),
    ),
    "III": (
        (
            "34705.29",
            "37453.78",
            "40298.69",
            "43229.93",
            "48444.65",
            "52630.03",
            "57987.83",
        ),
        (
            "35288.37",
            "38083.06",
            "40975.73",
            "43956.05",
            "49258.49",
            "53514.19",
            "58961.99",
        ),
    ),
}


@pytest.mark.parametrize(
    ("level", "year", "service", "annual"),
    [
        (level, year, service, annual)
        for level, years in _C4.items()
        for year, values in zip((2026, 2027), years, strict=True)
        for service, annual in zip((0, 3, 8, 13, 17, 22, 30), values, strict=True)
    ],
)
def test_researcher_service_band_salary(
    level: str, year: int, service: int, annual: str
) -> None:
    """Art. 12 and C4 p. 25: the annual number divided by twelve, not thirteen."""
    hired = date(year - service, 1, 1)
    result = (
        _run_2027(level, 3, hired)
        if year == 2027
        else commercio_run(
            ccnl_id="enti-ricerca-aran",
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(hired),
        )
    )
    expected = (Decimal(annual) / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert (
        sum(amounts(result, "base_salary") + amounts(result, "seniority")) == expected
    )


def test_locally_determined_and_legacy_entity_allowance() -> None:
    """C5 p. 26: IV rises 313.80 yearly in 2027; 2024 C5 p. 58 adds 625.70.

    For a caller-stated EUR 1,200 annual prior entitlement and EUR 80
    unabsorbed 1995 personal difference: June 2027 pays 1200 + 625.70
    + 313.80 + 80 = 2219.50. Article 44 cc. 1-4 p. 101 pays the annual
    part in June and leaves the separate monthly part to the body.
    """
    result = _run_2027(
        "IV",
        6,
        date(2020, 1, 1),
        BonusEvent(date(2027, 6, 10), Decimal("2219.50"), tfr_relevant=True),
    )
    assert [d.amount for d in result.decisions if d.capability == "bonus"] == [
        Decimal("2219.50")
    ]


def test_monthly_entity_component_is_the_bodys_stated_amount() -> None:
    """1994-1997 art. 44(4) p. 101: EUR 720 / 12 = EUR 60 each month."""
    element = IndividualElement("entity_monthly", Decimal(60), extra_months=False)
    paid = commercio_run(
        individual_elements=(element,),
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    without = commercio_run(
        individual_elements=(),
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    assert paid.period_gross - without.period_gross == Decimal("60.00")


def test_agency_worker_locally_agreed_bonus() -> None:
    """Art. 143(4) p. 170: local performance award, caller states EUR 150."""
    result = commercio_run(
        BonusEvent(date(2026, 3, 10), Decimal(150)),
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
    )
    assert [d.amount for d in result.decisions if d.capability == "bonus"] == [
        Decimal("150.00")
    ]
