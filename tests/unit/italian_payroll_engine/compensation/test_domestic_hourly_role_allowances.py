"""Domestic non-live-in 2026 hourly role allowances.

80 hours x 0.84 = 67.20 for BS; 80 x 0.70 = 56.00 for CS/DS;
certification stays 30.27 a month.
Tabella C gives BS 1291.33 and CS 1438.67 as monthly-equivalent bases.
"""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.hourly.rules import (
    pay_hourly_allowances,
)
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRequiredFactError


def test_hourly_rate_cannot_double_count_monthly_pay() -> None:
    """Hourly 0.84 must not also create a nonzero monthly allowance."""
    source = load_ccnl("lavoro-domestico-non-convivente")
    allowance = source.level_by_code("BS").fixed_allowances[0]
    invalid = allowance.model_dump()
    invalid["monthly"]["periods"][0]["value"] = Decimal(1)
    with pytest.raises(ValidationError, match="zero monthly amount"):
        Allowance.model_validate(invalid)


def test_active_hourly_role_requires_paid_hours() -> None:
    """An active 0.84/hour role cannot silently earn zero without paid hours."""
    source = load_ccnl("lavoro-domestico-non-convivente")
    allowance = source.level_by_code("BS").fixed_allowances[0]
    chain = MonthlyPayChain(
        base=Decimal("1291.33"),
        seniority=Decimal(0),
        allowances=((allowance, Decimal(0)),),
    )
    with pytest.raises(MissingRequiredFactError, match="paid hours"):
        pay_hourly_allowances(chain, None, date(2026, 3, 1))
