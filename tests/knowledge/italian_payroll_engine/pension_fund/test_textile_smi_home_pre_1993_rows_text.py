"""SMI signed 2022 PDF p. 201 point 9, renewal p. 25.

For EUR 1,000 full tariff of which EUR 800 is ERN, the worker pays
EUR 12 (1.5% x 800), the firm EUR 13.92 (1.74% x 800), and EUR 16
(2% x 800) of the home worker's TFR substitute goes to Previmoda.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts, PeriodResult
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    PensionFundEnrolment,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")


def _run(
    facts: HomeWorkFacts,
    *,
    transfer: bool = True,
    share: Decimal = Decimal(1),
) -> PeriodResult:
    return commercio_run(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        roles=frozenset({
            "lavorante_a_domicilio",
            "home_worker_pre_1993_public_insurance",
        }),
        pension_fund=PensionFundEnrolment(
            "PREVIMODA",
            Decimal("0.015"),
            tfr_to_fund=transfer,
            tfr_share=share,
            enrolled_on=date(2020, 1, 1),
        ),
        facts=PeriodFacts(home_work=facts),
    )


def test_pre_1993_home_worker_ern_fund_and_substitute() -> None:
    """The fund takes 2% of ERN, not 2% of the entire tariff."""
    result = _run(HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(800)))
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("pension_fund_employee")
    ] == [Decimal("12.00")]
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("pension_fund_employer")
    ] == [Decimal("13.92")]
    assert [
        entry.amount
        for entry in result.ledger_entries
        if entry.account is AccountKind.PENSION_FUND_TFR
    ] == [Decimal("16.00")]


def test_pre_1993_home_worker_requires_separate_ern_tariff() -> None:
    """A gross tariff cannot be silently treated as its ERN-only portion."""
    with pytest.raises(InvalidInputError):
        _run(HomeWorkFacts(Decimal(1000)))
    with pytest.raises(InvalidInputError):
        HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(1001))


@pytest.mark.parametrize(
    ("transfer", "share"),
    [(False, Decimal(1)), (True, Decimal("0.5"))],
)
def test_pre_1993_fund_rejects_wrong_transfer_choices(
    transfer: bool, share: Decimal
) -> None:
    """The ERN-based 2% is not a caller-chosen share of net TFR."""
    with pytest.raises(InvalidInputError):
        _run(
            HomeWorkFacts(Decimal(1000), ern_tariff_pay=Decimal(800)),
            transfer=transfer,
            share=share,
        )
