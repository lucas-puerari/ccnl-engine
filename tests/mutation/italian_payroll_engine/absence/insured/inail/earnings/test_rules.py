"""The twelfths of the extra months in the average daily pay of INAIL.

3,000 a month over 160 hours, 40 hours a week: 3,000 / 160 x 40 / 6 = 125 a
day; two extra months add 125 x 2 / 12 = 20.83.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.inail.earnings.rules import (
    counted_daily,
    daily_ratei,
    monthly_daily,
    ratei_apart,
)
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InjuryRules

_DAILY = Decimal(125)


def _injury(ccnl_id: str) -> InjuryRules:
    work_rules = load_ccnl(ccnl_id).work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    assert work_rules.insured_absence.injury is not None
    return work_rules.insured_absence.injury


def test_the_daily_pay_is_a_sixth_of_the_week() -> None:
    """The base, the scatti and nothing of the extra months."""
    pay = MonthPay(
        chain=MonthlyPayChain(
            base=Decimal(2900), seniority=Decimal(100), allowances=()
        ),
        quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        extra_months=2,
        employee_rate=Decimal("0.0919"),
    )
    rates = load_insured_absence_rates().injury
    assert monthly_daily(pay, Decimal(160), Decimal(40), rates) == _DAILY


@pytest.mark.parametrize(
    ("extra", "ratei"),
    [(0, 0), (1, "10.4167"), (Decimal("1.5"), "15.625"), (2, "20.8333")],
)
def test_each_extra_month_adds_a_twelfth(
    extra: int | Decimal, ratei: str | int
) -> None:
    """125 / 12 for each month, half of it for half a quattordicesima."""
    assert round(daily_ratei(_DAILY, extra, None), 4) == Decimal(ratei)


def test_the_amount_of_the_claim_replaces_the_twelfths() -> None:
    """A stated zero is an amount too."""
    assert daily_ratei(_DAILY, 2, Decimal("8.39")) == Decimal("8.39")
    assert daily_ratei(_DAILY, 2, Decimal(0)) == 0


def test_a_silent_ccnl_counts_the_twelfths_with_the_rest() -> None:
    """The whole indemnity is set against the top-up, or paid by the law alone."""
    for rules in (None, _injury("commercio-confcommercio")):
        assert not ratei_apart(rules)
        assert round(counted_daily(rules, _DAILY, 2, None), 2) == Decimal("145.83")
        assert counted_daily(rules, _DAILY, 2, Decimal(5)) == Decimal(130)


@pytest.mark.parametrize(
    "ccnl_id", ["autoscuole-unasca", "logistica-trasporto-confetra"]
)
def test_a_clause_on_the_twelfths_keeps_them_apart(ccnl_id: str) -> None:
    """Withheld with the extra months, or kept by the employer."""
    rules = _injury(ccnl_id)
    assert ratei_apart(rules)
    assert counted_daily(rules, _DAILY, 2, Decimal(5)) == _DAILY


def test_the_operai_of_the_edilizia_have_one_overall_increase() -> None:
    """Their claim holds no extra month: the daily pay stays bare."""
    rules = _injury("edilizia-ance")
    assert rules.hourly_integration is not None
    assert ratei_apart(rules)
