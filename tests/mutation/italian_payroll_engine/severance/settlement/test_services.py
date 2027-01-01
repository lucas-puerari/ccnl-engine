"""Months of service and average rate of the TFR settlement.

Art. 2120 c. 1 c.c.: "computandosi come mese intero le frazioni di mese
uguali o superiori a 15 giorni".  Art. 19 c. 1 TUIR: the rate is the
average IRPEF rate of the TFR over the years of service times 12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.severance.loaders import load_tfr_settlement_rules
from italian_payroll_engine.severance.settlement.models import (
    TfrFixedTermDeduction,
    TfrReferenceIncome,
    TfrSeparateTaxation,
    TfrServicePeriod,
    TfrSettlementRules,
)
from italian_payroll_engine.severance.settlement.services import (
    average_rate,
    months_of_service,
)
from italian_payroll_engine.severance.settlement.tax.rules import fixed_term_deduction
from italian_payroll_engine.types import Bracket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_RULES = TfrSettlementRules(
    year=2026,
    separate_taxation=TfrSeparateTaxation(),
    reference_income=TfrReferenceIncome(multiplier=Decimal(12)),
    service_period=TfrServicePeriod(month_minimum_days=15),
    fixed_term_deduction=TfrFixedTermDeduction(
        per_year=Decimal("61.97"), max_months=24
    ),
)
_BRACKETS = (
    Bracket(up_to=Decimal(28000), rate=Decimal("0.23")),
    Bracket(up_to=Decimal(50000), rate=Decimal("0.33")),
    Bracket(up_to=None, rate=Decimal("0.43")),
)


@pytest.mark.parametrize(
    ("started_on", "ended_on", "months"),
    [
        (date(2024, 1, 1), date(2026, 10, 31), 34),
        (date(2026, 1, 17), date(2026, 3, 31), 3),
        (date(2026, 1, 18), date(2026, 3, 31), 2),
        (date(2026, 2, 1), date(2026, 2, 28), 1),
        (date(2026, 3, 1), date(2026, 4, 14), 1),
        (date(2026, 3, 1), date(2026, 4, 15), 2),
        (date(2026, 3, 10), date(2026, 3, 20), 0),
    ],
)
def test_a_fraction_of_at_least_15_days_is_a_month(
    started_on: date, ended_on: date, months: int
) -> None:
    """Whole months count; a part month counts from its 15th day."""
    assert months_of_service(started_on, ended_on, 15) == months


def test_the_average_rate_spans_the_brackets() -> None:
    """EUR 12,000 over 48 months: reference income 36,000.

    IRPEF = 28,000 x 23% + 8,000 x 33% = 9,080; rate = 9,080 / 36,000.
    """
    reference, rate, scale = average_rate(Decimal(12000), 48, _BRACKETS, _RULES)
    assert reference == Decimal(36000)
    assert rate == Decimal(9080) / Decimal(36000)
    assert scale == "2026"


@pytest.mark.parametrize("year", [2026, 2027])
@pytest.mark.parametrize(
    ("income", "ordinary", "chosen", "historical"),
    [
        # 6,440 + 7,260 + 4,300 beats 5,980 + 2,475 + 10,335.
        (60000, "18000", "18000", False),
        # 6,440 + 7,260 + 12,792.50 ties 5,980 + 2,475 + 18,037.50.
        (79750, "26492.50", "26492.50", False),
        # 5,980 + 2,475 + 22,035 beats 6,440 + 7,260 + 17,200.
        (90000, "30900", "30490", True),
        # 5,980 + 2,475 + 25,935 + 8,600 beats 6,440 + 7,260 + 30,100.
        (120000, "43800", "42990", True),
    ],
)
def test_the_lower_scale_sets_the_reference_rate(
    year: int, income: int, ordinary: str, chosen: str, historical: bool
) -> None:
    """The safeguard uses the lower gross tax, keeping the year on ties."""
    rules = load_tfr_settlement_rules(year)
    assert rules is not None
    reference = Decimal(income)
    brackets = load_year_rules(year, TaxSector.INDUSTRIA, 20).irpef_brackets
    assert average_rate(reference, 144, brackets, _RULES)[:2] == (
        reference,
        Decimal(ordinary) / reference,
    )
    assert average_rate(reference, 144, brackets, rules) == (
        reference,
        Decimal(chosen) / reference,
        "2006" if historical else str(year),
    )


@pytest.mark.parametrize(("taxable", "months"), [(Decimal(0), 12), (Decimal(1), 0)])
def test_nothing_taxable_has_no_rate(taxable: Decimal, months: int) -> None:
    """No taxable or no month of service: zero income and rate."""
    assert average_rate(taxable, months, _BRACKETS, _RULES) == (
        Decimal(0),
        Decimal(0),
        "2026",
    )


@pytest.mark.parametrize(
    ("contract", "months", "hours", "deduction"),
    [
        # 61.97 * 20 / 12 = 103.283.
        (FixedTerm(), 20, None, "103.28"),
        # Two years, the longest term that takes it: 61.97 * 2.
        (FixedTerm(), 24, None, "123.94"),
        (FixedTerm(), 25, None, "0"),
        # Half time: 103.283 / 2 = 51.64.
        (FixedTerm(), 20, (20, 40), "51.64"),
        (FixedTerm(), 20, (40, 40), "103.28"),
        (FixedTerm(), 20, (20, None), "103.28"),
        (FixedTerm(), 20, (None, 40), "103.28"),
        (Permanent(), 20, None, "0"),
    ],
)
def test_the_deduction_of_a_short_fixed_term(
    contract: FixedTerm | Permanent,
    months: int,
    hours: tuple[int | None, int | None] | None,
    deduction: str,
) -> None:
    """Art. 19 c. 1-ter TUIR: a fixed term of up to two years, by the month."""
    weekly, full = (None, None) if hours is None else hours
    request = SimpleNamespace(
        contract_type=contract,
        weekly_hours=None if weekly is None else SimpleNamespace(value=weekly),
        full_time_weekly_hours=None if full is None else SimpleNamespace(value=full),
    )
    ctx = cast("RunContext", SimpleNamespace(request=request))

    assert fixed_term_deduction(ctx, _RULES, months) == Decimal(deduction)


def test_a_death_before_five_years_states_the_deemed_service() -> None:
    """Tessile SMI art. 79, one month served: 59 more at 1,853.17 x 13 / 12 / 13.5."""
    ended = date(2026, 1, 31)
    result = commercio_run(
        TerminationTFREvent(ended, eligible_death_survivor=True),
        month=1,
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), ended, TerminationCause.DEATH
        ),
    )

    (due,) = (d for d in result.decisions if d.reason_code == "tfr_due")
    assert due.inputs["eligible_death_survivor"] == "true"
    assert due.inputs["conventional_tfr"] == Decimal("8773.96")
