"""Aziende termali art. 82 (PDF p. 69): the renewal increase taxed at 5% in 2026.

L. 199/2025 art. 1 c. 7: the increases paid in 2026 under a renewal signed
from 2024 to 2026 bear 5%, for a private worker with 33,000 euro or less in
2025, unless the worker waives it in writing.  The agreement was signed on 8
October 2024; the first column of the table is the minimo before it.

March 2026, hired on 1 January 2025, 30,000 in 2025, by hand:

- level 5: 940.47 - 824.69 = 115.78, tax 5.79.  Taxable 1,464.11 - 147.42 =
  1,316.69, less the increase 1,200.91.  IRPEF 23% less the deduction of art.
  13 TUIR for 31 days: 302.84 - 236.20 = 66.64 before, 276.21 - 248.79 = 27.42
  after.  Somma esente (L. 207/2024 art. 1 c. 4) 4.8%: 63.20 and 57.64.
  Net: 39.22 - 5.79 - 5.56 = 27.87 more;
- level 3: 1,155.20 - 1,013.01 = 142.19, tax 7.11.  Without the increase the
  year falls from 21,240 to 19,251, under 20,000: the further deduction of c. 6
  (84.93 for 31 days) ends and the somma esente of c. 4 (66.03) begins.
  IRPEF 349.10 - 214.76 - 84.93 = 49.41 before, 316.40 - 230.24 = 86.16 after.
  Net: -36.75 - 7.11 + 66.03 = 22.17 more, less than at level 5.

An apprentice towards level 5 is paid as a level 6 for nine months (art. 13):
825.28 - 723.72 = 101.56, tax 5.08; then halfway to level 5, 882.87 less the
half of 723.72 and 824.69: 108.67, tax 5.43.  The run takes the increase of
level 5 in proportion to the minimo paid, 101.60 and 108.69: the same tax.

The 5% can cost more than it saves.  Level 5, 16 hours of 40, 12,000 in 2025:
the deduction already covers the IRPEF, so nothing is saved.  The increase is
115.78 x 0.4 = 46.31, tax 2.32; the somma esente, 7.1% of the taxable income
less the increase, falls from 37.39 to 34.10: 5.61 less than with the waiver.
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
    Apprentice,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    SubstituteTaxRegime,
    WeeklyHours,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")

_HIRED = date(2025, 1, 1)
_ELIGIBLE = PriorYearTaxFacts(employment_income=Decimal(30000))
_WAIVED = PriorYearTaxFacts(
    employment_income=Decimal(30000),
    waived_regimes=frozenset({SubstituteTaxRegime.RINNOVO}),
)
_ABOVE = PriorYearTaxFacts(employment_income=Decimal("33000.01"))


def _run(
    level: str,
    prior: PriorYearTaxFacts,
    month: int = 3,
    contract: Permanent | Apprentice | None = None,
    hours: int = 40,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 28),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                sector=EmploymentSector.PRIVATE,
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            prior_year=prior,
            facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="A005",
                family_composition=FamilyComposition(),
            ),
        )
    )


def _tax(result: PeriodResult) -> CalculationDecision:
    (found,) = (d for d in result.decisions if d.capability == "rinnovo_substitute_tax")
    return found


@pytest.mark.parametrize(
    ("level", "tax", "more"), [("5", "5.79", "27.87"), ("3", "7.11", "22.17")]
)
def test_the_increase_of_the_renewal_bears_five_per_cent(
    level: str, tax: str, more: str
) -> None:
    """The net against the one of a worker who waives the 5%."""
    result, waived = _run(level, _ELIGIBLE), _run(level, _WAIVED)

    assert _tax(result).amount == Decimal(tax)
    assert _tax(waived).amount == Decimal(0)
    assert result.period_net - waived.period_net == Decimal(more)
    assert result.period_gross == waived.period_gross


@pytest.mark.parametrize(
    ("level", "month", "increase"),
    [
        ("5", 3, "115.78"),
        ("5", 7, "146.95"),
        ("5", 12, "178.13"),
        ("3", 12, "218.75"),
        ("1", 12, "318.75"),
    ],
)
def test_every_tranche_of_the_renewal_counts(
    level: str, month: int, increase: str
) -> None:
    """In December 2026 the increase is the whole one of the table."""
    found = _tax(_run(level, _ELIGIBLE, month))

    assert found.inputs["increment"] == Decimal(increase)


@pytest.mark.parametrize(
    ("prior", "reason"),
    [
        (_WAIVED, "waived_by_worker"),
        (_ABOVE, "prior_income_above_ceiling"),
        (PriorYearTaxFacts(), "prior_income_unknown"),
    ],
    ids=["waived", "above-the-ceiling", "not-stated"],
)
def test_the_others_pay_the_ordinary_tax(prior: PriorYearTaxFacts, reason: str) -> None:
    """An income of 2025 not stated is asked for, and the run is provisional."""
    result = _run("5", prior)
    asked = [i.fact for i in result.issues if i.code == "rinnovo_eligibility_unknown"]

    assert _tax(result).reason_code == reason
    assert _tax(result).amount == Decimal(0)
    assert asked == (["employment_income"] if reason == "prior_income_unknown" else [])


@pytest.mark.parametrize(
    ("months", "tax", "more"),
    [(3, "5.08", "24.47"), (12, "5.43", "26.18")],
    ids=["level-below", "halfway"],
)
def test_an_apprentice_pays_on_the_increase_of_the_pay_received(
    months: int, tax: str, more: str
) -> None:
    """The increase follows the lower minimo, not the one of the destination."""
    apprentice = Apprentice(months_elapsed=months)
    result = _run("5", _ELIGIBLE, contract=apprentice)
    waived = _run("5", _WAIVED, contract=apprentice)

    assert _tax(result).amount == Decimal(tax)
    assert result.period_net - waived.period_net == Decimal(more)


def test_a_short_part_time_loses_by_the_five_per_cent() -> None:
    """Without IRPEF to save, the 5% and the lower somma esente cost 5.61."""
    low = Decimal(12000)
    waiver = frozenset({SubstituteTaxRegime.RINNOVO})
    result = _run("5", PriorYearTaxFacts(employment_income=low), hours=16)
    waived = _run(
        "5",
        PriorYearTaxFacts(employment_income=low, waived_regimes=waiver),
        hours=16,
    )

    assert _tax(result).amount == Decimal("2.32")
    assert result.period_net - waived.period_net == Decimal("-5.61")
