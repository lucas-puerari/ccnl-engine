"""The variable elements of the days away, for the TFR base."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms, insured_terms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import ContributableHours, WorkerCategory
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.variable_pay.reflection.policies import suspension_tfr

_DAY = date(2026, 3, 2)


def _terms(share: str, **piecework: str) -> InsuredTerms:
    return InsuredTerms(
        employed=(_DAY.replace(day=1), _DAY.replace(day=31)),
        pay=MonthPay(
            chain=MonthlyPayChain(
                base=Decimal(2600), seniority=Decimal(0), allowances=()
            ),
            quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
            extra_months=1,
            employee_rate=Decimal("0.09"),
            agreed_share=Decimal(share) / 2,
            tfr_share=Decimal(share),
            piecework={
                _DAY + timedelta(int(name[1:])): Decimal(value)
                for name, value in piecework.items()
            },
        ),
        rates=bundled_repository().load_insured_absence_rates(),
        rules=None,
        hourly_divisor=Decimal(173),
        weekly_hours=Decimal(40),
        permanent=True,
        rule="rule",
        rule_version="1",
    )


@pytest.mark.parametrize(
    ("share", "units", "amount"),
    [
        ("500", "5", "96.15"),
        ("500", "26", "500.00"),
        ("500", "0", "0"),
        ("0", "5", "0"),
    ],
)
def test_the_days_take_their_share_of_the_month(
    share: str, units: str, amount: str
) -> None:
    """A twenty-sixth a day, to the cent."""
    assert suspension_tfr(_terms(share), Decimal(units), ()) == Decimal(amount)


def test_the_piecework_is_that_of_the_days_away() -> None:
    """Round only after adding 500 x 5 / 26, 12.00 and 6.004: EUR 114.16."""
    terms = _terms("500", d0="12", d1="6.004", d2="99")

    assert suspension_tfr(terms, Decimal(5), (_DAY, _DAY + timedelta(1))) == Decimal(
        "114.16"
    )


def test_the_suspension_adds_the_pay_of_scheduled_hours() -> None:
    """Monday adds 8 hours at EUR 12.50; Sunday adds nothing for an hourly worker."""
    request = PeriodCalculationRequest(
        ccnl_id="edilizia-artigianato-cna",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        period_id=PeriodId(2026, 3),
        payment_date=_DAY.replace(day=27),
        employer=EmployerProfile(headcount=Headcount(10)),
        ordinary_hours_worked=ContributableHours(Decimal(8)),
    )
    run = build_context(request, bundled_repository(), bundled_policies())
    terms = insured_terms(run)
    assert terms.absence is not None
    priced = replace(terms, absence=replace(terms.absence, tfr_hour=Decimal("12.50")))

    assert suspension_tfr(priced, Decimal(0), (_DAY, _DAY + timedelta(6))) == Decimal(
        100
    )


@pytest.mark.parametrize("has_terms", [False, True])
def test_without_the_pay_of_the_month_nothing_is_added(*, has_terms: bool) -> None:
    """A CCNL without a daily quota deducts no day either."""
    terms = replace(_terms("0"), pay=None) if has_terms else None
    assert suspension_tfr(terms, Decimal(5), (_DAY,)) == 0
