"""Maternity targets change on the day leave is taken, not when it began."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.maternity.models import (
    MaternityRateChange,
    MaternityRules,
)
from italian_payroll_engine.absence.insured.rules import MonthPay, maternity_pay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

_CHANGE = date(2026, 12, 4)


def _rules() -> MaternityRules:
    """Use a real source for a synthetic, generic 90-to-100 percent change.

    Returns:
        The dated maternity rule.
    """
    work = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work is not None
    assert work.insured_absence is not None
    maternity = work.insured_absence.maternity
    assert maternity is not None
    source = maternity.provenance
    return MaternityRules(
        integration_rate=Decimal("0.90"),
        integration_rate_changes=(
            MaternityRateChange(valid_from=_CHANGE, rate=Decimal(1), provenance=source),
        ),
        integration_whole_leave=True,
        provenance=source,
    )


def test_rate_on_day_before_and_on_change() -> None:
    """The dated rate takes effect on 4 December, not on 3 December."""
    rules = _rules()
    assert rules.rate_on(date(2026, 12, 3)) == Decimal("0.90")
    assert rules.rate_on(_CHANGE) == Decimal(1)


def test_leave_started_before_change_is_split_on_change() -> None:
    """Six days of 100: three at 90%-80%=10, three at 100%-80%=20, total 90."""
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    result = maternity_pay(
        date(2026, 12, 1),
        date(2026, 12, 6),
        date(2026, 11, 1),
        pay,
        load_insured_absence_rates().maternity,
        _rules(),
        Decimal(100),
    )
    assert result.integration == Decimal(90)
