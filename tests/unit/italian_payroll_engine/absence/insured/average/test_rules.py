"""The injury top-up on the average daily pay of INAIL, not on the quotas.

INAIL's daily earnings are 3,000 / 160 x 40 / 6 = 125, the contractual daily
quota is 3,000 / 30 = 100: the two bases give different amounts.  The pay has no
extra month: their twelfths are in ``inail/earnings/test_rules.py``.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.average.rules import average_top_up
from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.models import InjuryRules
from italian_payroll_engine.absence.insured.rules import InsuredPay, MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

_DAY = date(2026, 3, 19)
_NEXT = date(2026, 3, 20)


def _rules(**update: object) -> InjuryRules:
    work_rules = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    assert work_rules.insured_absence.injury is not None
    return work_rules.insured_absence.injury.model_copy(update=update)


def _paid(
    first: date,
    last: date,
    injury_on: date,
    rules: InjuryRules,
    holidays: frozenset[date] = frozenset(),
) -> InsuredPay:
    pay = MonthPay(
        chain=MonthlyPayChain(base=Decimal(3000), seniority=Decimal(0), allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        extra_months=0,
        employee_rate=Decimal("0.0919"),
    )
    return injury_pay(
        first,
        last,
        injury_on,
        pay,
        Decimal(160),
        Decimal(40),
        load_insured_absence_rates().injury,
        rules,
        holidays,
    )


def test_the_top_up_is_what_the_days_lack_and_only_of_the_days_that_lack() -> None:
    """75 less 60, nothing at 75, and what INAIL pays above takes nothing."""
    shares = {
        _DAY: Decimal(60),
        _NEXT: Decimal(75),
        date(2026, 3, 21): Decimal(80),
        date(2026, 3, 22): Decimal("74.996"),
    }
    assert average_top_up(Decimal("0.75"), Decimal(100), shares) == (
        Decimal("15.00"),
        frozenset({_DAY, date(2026, 3, 22)}),
    )


def test_nothing_is_topped_up_when_inail_pays_nothing() -> None:
    """No day of INAIL, no top-up."""
    assert average_top_up(Decimal("0.75"), Decimal(100), {}) == (
        Decimal(0),
        frozenset(),
    )


def test_the_run_measures_the_days_of_inail_on_its_daily_pay() -> None:
    """Two days: 0.75 x 125 - 75 = 18.75 each, not 0.75 x 100 - 75 = 0."""
    paid = _paid(_DAY, _NEXT, date(2026, 3, 15), _rules())
    assert paid.integration == Decimal("37.50")
    assert paid.topped_up == frozenset({_DAY, _NEXT})
    by_quota = _paid(_DAY, _NEXT, date(2026, 3, 15), _rules(average_pay=False))
    assert by_quota.integration == 0
    assert by_quota.topped_up == frozenset()


def test_a_holiday_goes_from_the_top_up_already_due_to_the_contract_day() -> None:
    """The holiday adds 100 - 93.75 = 6.25 to the 37.50 of the two days."""
    paid = _paid(_DAY, _NEXT, date(2026, 3, 15), _rules(), frozenset({_DAY}))
    assert paid.integration == Decimal("43.75")


def test_the_top_up_ends_when_inail_pays_the_share_itself() -> None:
    """INAIL pays 75% from the 91st day: 1 April is the last one topped up."""
    paid = _paid(date(2026, 4, 1), date(2026, 4, 3), date(2026, 1, 1), _rules())
    assert paid.integration == Decimal("18.75")
    assert paid.topped_up == frozenset({date(2026, 4, 1)})


def test_no_top_up_when_inail_does_not_insure_the_worker() -> None:
    """Art. 123: nothing is due when INAIL pays nothing."""
    rules = _rules(inail_indemnity=False)
    assert _paid(_DAY, _NEXT, date(2026, 3, 15), rules).integration == 0


@pytest.mark.parametrize(
    "update", [{"integration_rate": None}, {"net_basis": True}], ids=["none", "net"]
)
def test_the_average_pay_needs_a_gross_rate(update: dict[str, object]) -> None:
    """A base without a rate, or for a net one, is refused."""
    data = {**_rules().model_dump(), **update}
    with pytest.raises(ValidationError, match="needs a gross integration_rate"):
        InjuryRules.model_validate(data)
