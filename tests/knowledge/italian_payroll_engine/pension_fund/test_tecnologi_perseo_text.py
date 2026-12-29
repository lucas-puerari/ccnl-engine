"""University Perseo Sirio fund, already present in technologist data."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import contribute, resolve_terms

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_employee_and_employer_one_percent() -> None:
    """University 2008 art. 94(3), PDF p. 65, refers to fund financing.

    The fund schedule already recorded in the agreement sets one percent
    each for the employer and worker, on TFR-relevant pay. At the 2026 B1
    first-band monthly salary of EUR 2,878.15, each is EUR 28.78.
    Enrolment is an individual caller fact, not automatic for every worker.
    """
    ccnl = load_ccnl("universita-tecnologi-aran")
    terms = resolve_terms(
        ccnl,
        PensionFundEnrolment("PERSEO_SIRIO", Decimal("0.01"), True),
        None,
        date(2026, 3, 1),
        ComplementaryPensionRules(
            deduction_cap=Decimal(5300), solidarity_rate=Decimal("0.10")
        ),
        apprentice=False,
    )
    payment = contribute(terms, Decimal("2878.15"), Decimal(0))
    assert terms.employee_min_rate == Decimal("0.01")
    assert payment.employee == Decimal("28.78")
    assert payment.employer == Decimal("28.78")
    assert terms.tfr_notional
