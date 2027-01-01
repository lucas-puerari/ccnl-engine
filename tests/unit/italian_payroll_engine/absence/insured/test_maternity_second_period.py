"""Confetra maternity targets include, rather than add to, INPS pay."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.rules import MonthPay, maternity_pay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.term.rules import DailyQuota


def test_confetra_month_crosses_the_fifth_month() -> None:
    """June: 14 x (100 - 80) = 280; 16 x (50 - 80) floors at 0, not 800."""
    agreement = load_ccnl("logistica-trasporto-confetra")
    assert agreement.work_rules is not None
    assert agreement.work_rules.insured_absence is not None
    rules = agreement.work_rules.insured_absence.maternity
    assert rules is not None
    assert rules.integration_months == 5
    assert rules.next_integration_months == 1
    assert rules.next_integration_rate == Decimal("0.5")
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    args = (
        date(2026, 6, 1),
        date(2026, 6, 30),
        date(2026, 1, 15),
        pay,
        load_insured_absence_rates().maternity,
    )
    result = maternity_pay(*args, rules, Decimal(100))
    old_rules = rules.model_copy(update={"next_integration_rate": None})
    old = maternity_pay(*args, old_rules, Decimal(100))
    assert result.deduction == Decimal(3000)
    assert result.indemnity == Decimal(2400)
    assert old.integration == Decimal(280)
    assert result.integration == Decimal(280)

    # A smaller previous-month INPS base makes the second-period top-up payable.
    # 80% of 40 = 32 per day; first 14 x 68 = 952; next 16 x 18 = 288.
    old = maternity_pay(*args, old_rules, Decimal(40))
    result = maternity_pay(*args, rules, Decimal(40))
    assert result.indemnity == Decimal(960)
    assert old.integration == Decimal(952)
    assert result.integration == Decimal(1240)
    # The second period ends on 14 July; later days have no top-up.
    later = maternity_pay(
        date(2026, 7, 20), date(2026, 7, 31), args[2], pay, args[4], rules, Decimal(40)
    )
    assert later.integration == Decimal(0)


def test_the_stated_pay_is_set_against_both_periods() -> None:
    """June, 14 days in full and 16 at half, February pay 900 and two extra months.

    Daily base (900 + 150) / 30 = 35, INPS 80% * 35 * 30 = 840.  Counted 900 /
    30 * 80% * 30 = 720, over 0.9 = 800.  3000 * 14 / 30 - 800 * 14 / 30 =
    1026.67; 1500 * 16 / 30 - 800 * 16 / 30 = 373.33; 1400.00 together.
    """
    agreement = load_ccnl("logistica-trasporto-confetra")
    assert agreement.work_rules is not None
    assert agreement.work_rules.insured_absence is not None
    paid = maternity_pay(
        date(2026, 6, 1),
        date(2026, 6, 30),
        date(2026, 1, 15),
        MonthPay(
            MonthlyPayChain(Decimal(3000), Decimal(0), ()),
            DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
            2,
            Decimal("0.1"),
        ),
        load_insured_absence_rates().maternity,
        agreement.work_rules.insured_absence.maternity,
        Decimal(35),
        base_pay=InpsSicknessBase(Decimal(900), Decimal(0)),
    )

    assert paid.indemnity == Decimal(840)
    assert paid.integration == Decimal("1400.00")


def test_following_period_requires_complete_first_period() -> None:
    """Reject orphaned rates or durations rather than silently skipping a band."""
    agreement = load_ccnl("logistica-trasporto-confetra")
    assert agreement.work_rules is not None
    assert agreement.work_rules.insured_absence is not None
    rules = agreement.work_rules.insured_absence.maternity
    assert rules is not None
    with pytest.raises(ValidationError):
        type(rules).model_validate(
            rules.model_dump(exclude={"next_integration_months"})
        )
    with pytest.raises(ValidationError):
        type(rules).model_validate(rules.model_dump(exclude={"integration_months"}))


def test_parental_sixth_month_requires_a_following_period() -> None:
    """A parental target without a sixth-month rate must not pass validation."""
    agreement = load_ccnl("logistica-trasporto-confetra")
    assert agreement.work_rules is not None
    assert agreement.work_rules.insured_absence is not None
    rules = agreement.work_rules.insured_absence.maternity
    assert rules is not None
    data = rules.model_dump()
    data["next_integration_rate"] = None
    data["next_integration_months"] = None
    with pytest.raises(ValidationError, match="parental sixth month"):
        type(rules).model_validate(data)
