"""Direct checks of pension fund enrolment and employer rate selection."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.models import EmployerRateTier
from italian_payroll_engine.pension_fund.enrolment.rules import (
    check_category,
    check_tfr_only,
    checked_minimum,
    employer_series,
    fund_of,
)
from italian_payroll_engine.pension_fund.inputs import (
    PENSION_FEATURE,
    PensionFundEnrolment,
)

_DAY = date(2026, 3, 1)
_CCNL = load_ccnl("tabacco-apti")
_FUND = _CCNL.parameters.employer_funds[0]


def test_fund_lookup_reports_the_pension_feature() -> None:
    """An unknown code is rejected even when the agreement has another fund."""
    with pytest.raises(InvalidInputError) as error:
        fund_of(_CCNL, "UNKNOWN")
    assert error.value.feature == PENSION_FEATURE


def test_a_worker_outside_the_covered_category_gets_a_pension_error() -> None:
    """An office worker is not covered by a fund restricted to manual workers."""
    fund = _FUND.model_copy(update={"applies_to_categories": (WorkerCategory.OPERAIO,)})
    with pytest.raises(InvalidInputError) as error:
        check_category(fund, WorkerCategory.IMPIEGATO)
    assert error.value.feature == PENSION_FEATURE


@pytest.mark.parametrize(
    ("day", "rejected"), [(date(2026, 2, 28), False), (_DAY, True)]
)
def test_employee_minimum_starts_on_its_effective_date(
    day: date, rejected: bool
) -> None:
    """A 0.8% contribution is allowed before, but not from, the 1% minimum."""
    minimum = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal("0.01")),
        )
    )
    fund = _FUND.model_copy(update={"employee_min_rate": minimum})
    enrolment = PensionFundEnrolment(_FUND.code, Decimal("0.008"), tfr_to_fund=True)
    if not rejected:
        assert checked_minimum(fund, enrolment, day) is None
    else:
        with pytest.raises(InvalidInputError) as error:
            checked_minimum(fund, enrolment, day)
        assert error.value.feature == PENSION_FEATURE


def test_employer_series_uses_the_highest_eligible_tier() -> None:
    """At exactly 2% employee rate, the 3% employer tier takes priority over 2%."""
    low = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal("0.02")),
        )
    )
    high = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal("0.03")),
        )
    )
    fund = _FUND.model_copy(
        update={
            "employer_rate_tiers": (
                EmployerRateTier(employee_from=Decimal("0.01"), rate=low),
                EmployerRateTier(employee_from=Decimal("0.02"), rate=high),
            )
        }
    )
    enrolment = PensionFundEnrolment(_FUND.code, Decimal("0.02"), tfr_to_fund=True)
    assert employer_series(fund, enrolment, apprentice=False, erc=None).value_at(
        _DAY
    ) == Decimal("0.03")


@pytest.mark.parametrize(
    ("ccnl_id", "tfr_only", "refused"),
    [
        ("enti-ricerca-aran", True, True),
        ("enti-ricerca-aran", False, False),
        ("tabacco-apti", True, False),
    ],
)
def test_the_tfr_alone_is_for_private_employees(
    ccnl_id: str, tfr_only: bool, refused: bool
) -> None:
    """A public employee's TFR is an accrual that follows the contributions."""
    rate = Decimal(0) if tfr_only else Decimal("0.01")
    enrolment = PensionFundEnrolment("SIRIO", rate, tfr_to_fund=True)
    ccnl = load_ccnl(ccnl_id)

    if not refused:
        check_tfr_only(ccnl, enrolment)
        return
    with pytest.raises(InvalidInputError, match="cannot confer the TFR alone") as error:
        check_tfr_only(ccnl, enrolment)
    assert error.value.feature == PENSION_FEATURE
