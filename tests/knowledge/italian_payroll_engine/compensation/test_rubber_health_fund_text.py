"""Signed 2023 renewal, Title IV paragraphs A-C, PDF pp. 6-7.

From January 2024 the employer owes EUR 14 monthly for either the industry
health scheme or a qualifying company scheme. A worker choosing the upgraded
industry plan also has EUR 7 per month withheld. The base plan does not
require an optional statement from the worker. In 2023 the signed 2020
Titolo IV pp. 14-15 still applied: «€ 8,00 mensili a carico del lavoratore
aderente; € 8,00 mensili a carico dell'azienda». The 2023 renewal p. 7
explicitly keeps that rule for 2023.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.models import ContractualFund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def _funds() -> dict[str, ContractualFund]:
    return {
        fund.code: fund
        for fund in load_ccnl(
            "gomma-plastica-federazione-gomma-plastica"
        ).parameters.health_funds
    }


def test_2023_opted_in_worker_and_employer_each_pay_eight_euro() -> None:
    """The former 8+8 scheme applies only to a member in 2023."""
    fund = _funds()["fasg_p_2023"]
    assert fund.on_statement
    assert not fund.default_paid
    assert fund.employer is not None
    assert fund.employee is not None
    assert fund.employer.monthly is not None
    assert fund.employee.monthly is not None
    assert fund.employer.monthly.value_at(date(2023, 6, 1)) == Decimal(8)
    assert fund.employee.monthly.value_at(date(2023, 6, 1)) == Decimal(8)
    assert fund.employer.monthly.value_at(date(2024, 1, 1)) == Decimal(0)
    assert fund.employee.monthly.value_at(date(2024, 1, 1)) == Decimal(0)


def test_fasg_p_employer_pays_without_a_worker_option() -> None:
    """2023 renewal Title IV A 1 and C 6, p. 6: EUR 14 mandatory."""
    fund = _funds()["fasg_p"]
    assert fund.default_paid
    assert fund.excludes_probation
    assert fund.minimum_fixed_term_months == 12
    assert fund.apprentices_permanent
    assert fund.employer is not None
    assert fund.employer.monthly is not None
    assert fund.employer.monthly.value_at(date(2026, 1, 1)) == Decimal(14)
    assert not fund.extra_months


def test_company_scheme_and_optional_upgraded_plan() -> None:
    """2023 renewal Title IV C 7-8, pp. 6-7: EUR 14 or EUR 7."""
    scheme = _funds()["fasg_p_company"]
    assert scheme.on_statement
    assert scheme.employer is not None
    assert scheme.employer.monthly is not None
    assert scheme.employer.monthly.value_at(date(2026, 1, 1)) == Decimal(14)
    upgrade = _funds()["fasg_p_plus"]
    assert upgrade.opt_in_from == date(2024, 1, 1)
    assert upgrade.employee is not None
    assert upgrade.employee.monthly is not None
    assert upgrade.employee.monthly.value_at(date(2026, 1, 1)) == Decimal(7)
    assert upgrade.employer is not None
    assert upgrade.employer.monthly is not None
    assert upgrade.employer.monthly.value_at(date(2026, 1, 1)) == Decimal(0)


def test_unnamed_industry_fund_and_named_company_scheme_pay_once() -> None:
    """The worker gets one EUR 14 health contribution, not two."""
    ccnl = "gomma-plastica-federazione-gomma-plastica"
    for employer, fund in (
        (EMPLOYER, "fasg_p"),
        (
            replace(EMPLOYER, contractual_funds=frozenset({"fasg_p_company"})),
            "fasg_p_company",
        ),
    ):
        result = regular_period(ccnl_id=ccnl, level_code="I", employer=employer)
        contributions = {
            item.item_id: item.amount
            for item in result.pay_items
            if "fasg_p" in item.item_id
        }
        assert contributions == {f"{fund}_2026-01-regular_er": Decimal(14)}
