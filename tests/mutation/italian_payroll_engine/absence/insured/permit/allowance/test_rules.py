"""Direct checks of the bases for medical permits and marriage allowances."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.permit.allowance.rules import (
    hourly_marriage_pay,
    marriage_allowance,
    medical_base,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.mutation.italian_payroll_engine.absence.insured.permit.allowance import (
    test_handlers as cases,
)
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)
from tests.mutation.italian_payroll_engine.absence.insured.recall import (
    test_handlers as recall,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_D = Decimal
_DAY = date(2026, 3, 10)


@pytest.fixture
def terms() -> InsuredTerms:
    """Use the statutory marriage schedule and a controlled weekly schedule.

    Returns:
        The insured terms for a 30-hour default week.
    """
    insured = context().insured
    assert insured is not None
    payments = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=date(2026, 3, 1), value=_D(15)
            ),
            ValidityPeriod(valid_from=date(2026, 3, 1), valid_until=None, value=_D(13)),
        )
    )
    return replace(
        insured,
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=_D(30),
        week_days=None,
        contract_hours=None,
        monthly_payments=payments,
    )


@pytest.mark.parametrize(
    ("prior", "contract", "week_days", "rate"),
    [
        (_D(2880), None, None, "20"),
        (_D(2880), _D(48), 6, "15"),
        (None, _D(48), 6, "10.5"),
        (_D(0), None, None, "0"),
    ],
)
def test_medical_uses_prior_pay_or_the_current_fallback(
    terms: InsuredTerms,
    prior: Decimal | None,
    contract: Decimal | None,
    week_days: int | None,
    rate: str,
) -> None:
    """2880 with 15 pays is 120/day, or current 2160 with 14 pays is 84/day."""
    pay = replace(recall._PAY, chain=replace(recall._PAY.chain, base=_D(2160)))
    event = replace(
        cases._MEDICAL,
        permit_base_pay=None if prior is None else InpsSicknessBase(prior, _D(0)),
    )
    found, issues = medical_base(
        event, replace(terms, contract_hours=contract, week_days=week_days), pay
    )
    assert found == _D(rate)
    if prior is None:
        (issue,) = issues
        assert issue.capability == "disability_permits"
        assert (issue.code, issue.fact, issue.status, issue.cause, issue.blocks) == (
            "permit_base_pay_unknown",
            "permit_base_pay",
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
            True,
        )
    else:
        assert not issues


@pytest.mark.parametrize(
    ("net", "employee", "replaced"),
    [(False, "0.1", "646.15"), (True, "0.1", "717.94"), (True, "0.8", "2400")],
)
def test_marriage_allowance_gross_up_and_cap(
    terms: InsuredTerms, *, net: bool, employee: str, replaced: str
) -> None:
    """2400 x 7/26 = 646.15, or 717.94 before 10% contributions."""
    pay = replace(
        recall._PAY,
        chain=replace(recall._PAY.chain, base=_D(2400)),
        employee_rate=_D(employee),
    )
    assert marriage_allowance(pay, terms.rates.marriage_leave, net_basis=net) == (
        _D(7),
        _D("646.15"),
        _D(replaced),
    )


@pytest.mark.parametrize(
    ("share", "allowance", "top_up"),
    [(None, "420.63", "140.21"), (_D(".5"), "210.32", "70.10")],
)
def test_hourly_marriage_is_paid_at_the_premium_rate(
    terms: InsuredTerms,
    share: Decimal | None,
    allowance: str,
    top_up: str,
) -> None:
    """7/26 of 156 is 42 hours, with 56 total hours at 10.015 or half."""
    hourly = Mock(spec=HourlyTerms)
    hourly.base.return_value.rate = _D("10.015")
    adjusted = replace(terms, part_time=share, hourly_divisor=_D(156))
    found = hourly_marriage_pay(
        hourly, adjusted, terms.rates.marriage_leave, _D(56), _DAY
    )
    assert found == (_D(7), _D(allowance), _D(top_up))
    hourly.base.assert_called_once_with(
        _DAY,
        "the hourly base of a marriage leave",
        "disability_permits",
        supplement=True,
    )
