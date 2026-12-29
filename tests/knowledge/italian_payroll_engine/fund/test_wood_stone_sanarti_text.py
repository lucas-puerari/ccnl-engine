"""Art. 18, signed 2014 agreement, PDF pp. 18-19.

The employer contributes EUR 10.42 for twelve months for a covered worker,
including a permanent apprentice or a fixed-term employee hired for at least
12 months. Non-enrolment instead owes EUR 25 gross in each of 13 pays.
Wood D in January 2026 has minimum EUR 1,639.71: without enrolment the
ordinary gross is EUR 1,664.71, versus EUR 1,639.71 with enrolment.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_non_enrolled_sanarti_employee_receives_25_euros() -> None:
    """The art. 18 alternative replaces, rather than adds to, the fund charge."""
    missing = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=1,
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset()
        ),
    )
    enrolled = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=1,
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset({"sanarti"})
        ),
    )
    assert missing.period_gross - enrolled.period_gross == Decimal("25.00")


def test_unspecified_sanarti_enrolment_is_incomplete_not_free() -> None:
    """Art. 18 p. 18: the payer must state enrollment or non-enrollment.

    Enrollment costs EUR 10.42 monthly; non-enrollment pays EUR 25 gross.
    With neither fact the engine must flag the missing choice, not guess.
    """
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=1,
        employer=EmployerProfile(headcount=Headcount(10)),
    )
    assert any(issue.code == "contractual_funds_unknown" for issue in result.issues)
    assert all("sanarti" not in item.item_id for item in result.pay_items)


def test_sanarti_fixed_term_requires_twelve_months_in_original_contract() -> None:
    """An eleven-month first contract extended to a year does not qualify."""
    # Art. 18 excludes later extensions of a first term below twelve months.
    extended = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=3,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31)),
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset()
        ),
        contract_type=FixedTerm(
            renewals=1,
            term_ends_on=date(2026, 12, 31),
            first_term_ends_on=date(2026, 11, 30),
        ),
    )
    original_twelve = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=3,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31)),
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset()
        ),
        contract_type=FixedTerm(
            renewals=0,
            term_ends_on=date(2026, 12, 31),
            first_term_ends_on=date(2026, 12, 31),
        ),
    )
    assert all("sanarti" not in item.item_id for item in extended.pay_items)
    assert any(
        "sanarti" in item.item_id and item.amount == Decimal("25.00")
        for item in original_twelve.pay_items
    )


def test_sanarti_alternative_on_thirteenth() -> None:
    """EUR 25 is due on 13, not 12, monthly payments."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset()
        ),
    )
    assert any(
        "sanarti" in item.item_id and item.amount == Decimal("25.00")
        for item in result.pay_items
    )
