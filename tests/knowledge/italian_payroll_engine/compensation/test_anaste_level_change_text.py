"""ANASTE: the apprentices, and the pay when the job, the hours or the firm change.

CCNL 2026-2028, signed on 9 October 2026 (sha256 e02bac8a5fd3587d...), PDF
pages.  March 2026: level 4 1,562.10, 5 1,637.06, 3 1,487.96.

- Art. 22 (pp. 24-25): 12 months for levels 1 to 5, 90% of the minimo
  conglobato "dal 1° al 6° mese" and 95% after; 32 months for levels 6 to 10,
  90% to the 28th; no quadri.  "il trattamento normativo previsto dal presente
  CCNL per i lavoratori della qualifica" (c. 12): the increments too, whole.
- Art. 34 c. 4 (p. 42): in higher duties "limitatamente al periodo di effettiva
  adibizione, [...] trattamento corrispondente alla nuova attività svolta".
- Art. 35 c. 3 (p. 42): mixed duties, "limitatamente alle sole ore in cui le
  stesse risultano effettivamente svolte": eight hours at level 5 are 8 x 74.96
  / 164 = 3.66.
- Art. 36 (p. 43): the excess of a promotion stays "ad personam non assorbibile".
- Art. 37 c. 2 (p. 43): in a temporary unfitness, "il trattamento economico
  corrispondente alle mansioni di provenienza".
- Art. 81 c. 2 b (p. 69): the new contractor keeps the pay of the contract,
  "ivi compresi gli scatti di anzianità maturati".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.knowledge.italian_payroll_engine.anaste_cases import CCNL, HIRED, anaste_run
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")


@pytest.mark.parametrize(
    ("level", "elapsed", "pay"),
    [
        ("4", 5, "1405.89"),
        ("4", 6, "1484.00"),
        ("4", 12, "1562.10"),
        ("1", 0, "1165.89"),
        ("5", 0, "1473.35"),
        ("6", 27, "1526.73"),
        ("6", 28, "1611.55"),
        ("10", 0, "1774.92"),
    ],
)
def test_an_apprentice_is_paid_a_share_of_the_minimo(
    level: str, elapsed: int, pay: str
) -> None:
    """90%, 95% and the whole of it."""
    apprentice = Apprentice(months_elapsed=elapsed)
    result = anaste_run(level=level, contract_type=apprentice)

    assert result.period_gross == Decimal(pay)


def test_the_increment_of_an_apprentice_is_whole() -> None:
    """Level 8 with 36 months of service recognised: 90% of 1,769.59, 30.47."""
    result = anaste_run(
        level="8", hired=date(2023, 3, 1), contract_type=Apprentice(months_elapsed=20)
    )

    assert amounts(result, "base_salary") == [Decimal("1592.63")]
    assert amounts(result, "seniority") == [Decimal("30.47")]


def test_the_quadri_have_no_apprenticeship() -> None:
    """Art. 22 c. 7 stops at level 10."""
    with pytest.raises(OutOfScopeError, match="no apprenticeship track"):
        anaste_run(level="Q", contract_type=Apprentice(months_elapsed=0))


def test_the_days_of_the_higher_duties_are_paid_at_their_level() -> None:
    """Eight days, ten at level 5 and eight, each a 26th.

    480.65 + 629.64 + 480.65, the parts rounded to the cent.
    """
    period = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id=CCNL,
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(HIRED),
            seniority=SeniorityFact.since(HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(),
        opening_state=fresh_tax_year(2026),
    )
    split = tuple(
        MonthSegment(date(2026, 3, day), level)
        for day, level in ((1, "4"), (10, "5"), (21, "4"))
    )
    result = calculate_period(
        period.calculation_request(month_segments=split),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert amounts(result, "base_salary") == [Decimal("1590.94")]


@pytest.mark.parametrize(
    ("level", "kept", "pay"),
    [
        ("5", None, "1637.06"),
        ("5", "62.94", "1700.00"),
        ("3", "74.14", "1562.10"),
        ("4", "3.66", "1565.76"),
    ],
    ids=["promotion", "above-the-minimo", "unfit", "mixed-duties"],
)
def test_the_pay_kept_at_a_change(level: str, kept: str | None, pay: str) -> None:
    """The minimo of the level and what the worker has beside it."""
    elements = (
        ()
        if kept is None
        else (IndividualElement("ad_personam", Decimal(kept), absorbable=False),)
    )

    assert anaste_run(level=level, individual_elements=elements).period_gross == (
        Decimal(pay)
    )


def test_a_new_contractor_keeps_the_increments() -> None:
    """Hired on 1 March 2026 with the service from January 2023: one."""
    service = SeniorityFact.since(date(2023, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    result = anaste_run(hired=date(2026, 3, 1), seniority=service)

    assert amounts(result, "seniority") == [Decimal("27.89")]
