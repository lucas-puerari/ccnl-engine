"""Perseo Sirio fund of the university and research staff."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import contribute, resolve_terms
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("universita-tecnologi-aran")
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


@pytest.mark.parametrize(
    ("agreement", "level", "quota"),
    [
        pytest.param(
            "universita-aran",
            "COLLABORATORE",
            "21.32",
            marks=pytest.mark.census("universita-aran"),
        ),
        pytest.param(
            "enti-ricerca-aran",
            "VI",
            "21.70",
            marks=pytest.mark.census("enti-ricerca-aran"),
        ),
    ],
)
def test_enrolled_worker_and_employer_pay_one_percent_each(
    agreement: str, level: str, quota: str
) -> None:
    """University 2008 art. 94(3) PDF p. 65; research 2009 art. 12 PDF p. 5.

    "In misura paritetica [...] nella misura dell'1%" of the pay counted for
    the TFR. March 2026: Collaboratore 1,949.99 (2025-27 B2 p. 22) + 182.26
    Ateneo = 2,132.25, 1% = 21.32; research level VI 2,170.13 (C3), 1% = 21.70.
    """
    result = commercio_run(
        ccnl_id=agreement,
        level_code=level,
        pension_fund=PensionFundEnrolment("PERSEO_SIRIO", Decimal("0.01"), True),
    )
    for account in ("pension_fund_employer", "pension_fund_employee"):
        posted = (e.amount for e in result.ledger_entries if e.account == account)
        assert sum(posted, Decimal(0)) == Decimal(quota)
