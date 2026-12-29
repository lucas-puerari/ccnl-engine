"""School payroll on paid days and caller-stated awards, signed clauses."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    WorkerCategory,
)
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    march_run,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"


def test_site_allowance_continues_on_paid_days() -> None:
    """2007 Art. 101 c. 3 p. 93: the site allowance stays due on six leave days.

    The school states the assignment's EUR 120 monthly allowance; six days
    of the specified paid leave do not call for a second allowance payment.
    """
    result = march_run(
        _ID,
        "DOCENTE_SECONDARIA",
        WorkerCategory.IMPIEGATO,
        elements=(
            IndividualElement(
                code="site_allowance", monthly=Decimal("120.00"), extra_months=False
            ),
        ),
    )
    assert sum(
        (p.amount for p in result.pay_items if "site_allowance" in p.item_id),
        Decimal(0),
    ) == Decimal("120.00")


@pytest.mark.parametrize(
    ("level", "category", "annual"),
    [
        ("COLLABORATORE_SCOLASTICO", WorkerCategory.OPERAIO, "18175.08"),
        ("DOCENTE_SECONDARIA", WorkerCategory.IMPIEGATO, "25267.04"),
    ],
)
def test_fixed_term_sunday_and_weekday_holiday_keep_monthly_pay(
    level: str, category: WorkerCategory, annual: str
) -> None:
    """2007 Arts. 60 c. 2 p. 60 and 40 c. 3 p. 45: paid days.

    Sundays and holidays inside a fixed-term contract remain paid.
    May 2026 includes May Day and five Sundays; 2026 Table A2
    pp. 15-16 lists annual pay over 12 months.
    """
    result = commercio_run(
        month=5,
        ccnl_id=_ID,
        level_code=level,
        category=category,
        contract_type=FixedTerm(renewals=0),
        employment_period=EmploymentPeriod(date(2025, 9, 1)),
        roles=frozenset(),
    )
    assert sum(
        (p.amount for p in result.pay_items if p.item_id.startswith("base_salary")),
        Decimal(0),
    ) == (Decimal(annual) / 12).quantize(Decimal("0.01"))


def test_top_rated_local_award_uses_school_amount() -> None:
    """2024 Art. 19 cc. 1-3 p. 29: locally bargained increment.

    Supplementary bargaining fixes the increment at no less than 30% of
    the average positive award. If the average is EUR 100, a local EUR 30
    increment on a EUR 100 award is EUR 130; the caller supplies the
    approved total rather than a national rate.
    """
    result = march_run(
        _ID,
        "DOCENTE_SECONDARIA",
        WorkerCategory.IMPIEGATO,
        BonusEvent(date(2026, 3, 10), Decimal("130.00")),
    )
    assert sum(
        (p.amount for p in result.pay_items if p.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal("130.00")
