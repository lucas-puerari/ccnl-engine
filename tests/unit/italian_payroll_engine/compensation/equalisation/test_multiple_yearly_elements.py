"""Regression checks for multiple independent yearly guarantee elements."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.rules import (
    _above_ccnl,
    _amount,
    _pays,
    _ratio,
    equalisation_outcome,
)
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.inputs import BonusEvent, WelfareEvent
from tests.unit.italian_payroll_engine.compensation.equalisation import (
    test_studi_reference as studi,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("tessile-pmi-uniontessile")


def _request(
    hired: date,
    *,
    premium: bool | None = False,
    year: int = 2026,
    month: int = 6,
    ended: date | None = None,
    part_time: bool = False,
    qualifying_second_level_paid: Decimal | None = None,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            prior_year=PriorYearTaxFacts(),
            period_id=PeriodId(year=year, month=month),
            level_code="5",
            qualifying_second_level_paid=qualifying_second_level_paid,
            employment_period=EmploymentPeriod(hired, ended),
            individual_elements=(),
            weekly_hours=WeeklyHours(Decimal(20)) if part_time else None,
            full_time_weekly_hours=WeeklyHours(Decimal(40)) if part_time else None,
            employer=SimpleNamespace(
                second_level_premium=premium, second_level_elements=()
            ),
        ),
    )


def _amounts(request: PeriodCalculationRequest) -> list[Decimal]:
    outcome = equalisation_outcome(request, _CCNL, RunKind.REGULAR)
    return [event.amount for event in outcome.events]


@pytest.mark.census("tessile-pmi-uniontessile")
def test_two_yearly_elements_in_the_same_june() -> None:
    """Full 2025 and 2026: EUR 240 EGR + EUR 110 indemnity = EUR 350."""
    assert _amounts(_request(date(2020, 1, 1))) == [Decimal(240), Decimal(110)]


def test_march_hire_counts_the_payment_year() -> None:
    """March 10 through December: 10/12 * EUR 110 = EUR 91.67; no EGR."""
    assert _amounts(_request(date(2026, 3, 10))) == [Decimal("91.67")]


def test_january_hire_has_no_prior_year_egr() -> None:
    """Hired January 1: no 2025 EGR; 12/12 * EUR 110 = EUR 110."""
    assert _amounts(_request(date(2026, 1, 1))) == [Decimal(110)]


def test_known_termination_after_june_limits_payment_year_months() -> None:
    """March through September: 7/12 * EUR 110 = EUR 64.17 in June."""
    assert _amounts(_request(date(2026, 3, 10), ended=date(2026, 9, 30))) == [
        Decimal("64.17")
    ]


def test_generic_premium_closes_only_the_240_euro_element() -> None:
    """Only a payment under an implementing agreement offsets art. 12 ter."""
    assert _amounts(_request(date(2020, 1, 1), premium=True)) == [Decimal(110)]


@pytest.mark.parametrize(
    ("paid", "part_time", "remainder"),
    [
        ("0", False, "110"),
        ("50", False, "60"),
        ("109.99", False, "0.01"),
        ("110", False, None),
        ("110.01", False, None),
        ("20", True, "35"),
    ],
)
def test_only_the_qualifying_payment_offsets_the_proportional_guarantee(
    paid: str, part_time: bool, remainder: str | None
) -> None:
    """Subtract the worker's actual payment from the (possibly prorated) 110."""
    request = _request(
        date(2020, 1, 1),
        premium=True,
        part_time=part_time,
        qualifying_second_level_paid=Decimal(paid),
    )
    assert _amounts(request) == ([] if remainder is None else [Decimal(remainder)])


@pytest.mark.census("tessile-pmi-uniontessile")
def test_part_time_and_payment_month_service() -> None:
    """Half-time: 240/2 + 110/2 = EUR 175; no June service: EUR 0."""
    assert _amounts(_request(date(2020, 1, 1), part_time=True)) == [
        Decimal(120),
        Decimal(55),
    ]
    assert _amounts(_request(date(2026, 3, 10), ended=date(2026, 5, 31))) == []


def test_unknown_premium_does_not_withhold_the_110_element() -> None:
    """Only the EUR 240 element needs the generic bargaining fact."""
    result = equalisation_outcome(
        _request(date(2020, 1, 1), premium=None), _CCNL, RunKind.REGULAR
    )
    assert [event.amount for event in result.events] == [Decimal(110)]
    assert result.unknown_codes == ("elemento_garanzia_retributiva",)


@pytest.mark.parametrize(
    ("protected", "stated", "expected"),
    [(None, None, 210), (date(2025, 12, 31), None, 270), (None, Decimal(25), 25)],
)
def test_prior_year_individual_pay_uses_the_last_day(
    protected: date | None, stated: Decimal | None, expected: int
) -> None:
    """Six half-time months at 70 or 90 after absorption; stated 25 wins."""
    request = _request(date(2025, 7, 1), part_time=True)
    level = _CCNL.level_by_code("5")
    days = (date(2024, 1, 1), date(2025, 7, 1), date(2025, 12, 31), date(2026, 1, 1))
    salary = TimeSeries(
        periods=tuple(
            ValidityPeriod(valid_from=start, valid_until=end, value=Decimal(amount))
            for start, end, amount in zip(
                days, (*days[1:], None), (1000, 1010, 1030, 1060), strict=True
            )
        )
    )
    level = level.model_copy(update={"base_salary": salary})
    parameters = _CCNL.parameters.model_copy(
        update={"minimum_not_absorbed_from": protected}
    )
    ccnl = _CCNL.model_copy(update={"levels": (level,), "parameters": parameters})
    vars(request).update(
        individual_elements=(
            IndividualElement("excess", Decimal(100), absorbable=True, as_of=days[0]),
        ),
        prior_year=PriorYearTaxFacts(pay_above_ccnl=stated),
    )
    assert _above_ccnl(request, ccnl, Decimal("0.5")) == expected


@pytest.mark.parametrize(("weekly", "full"), [(20, None), (None, 40)])
def test_undeclared_hours_do_not_reduce_the_award(
    weekly: int | None, full: int | None
) -> None:
    """Either missing side of the part-time fraction yields full pay."""
    request = _request(date(2020, 1, 1))
    vars(request).update(
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
    )
    assert _ratio(request) == 1


@pytest.mark.parametrize(
    ("presented", "month", "kind", "expected"),
    [
        (date(2025, 12, 31), 2, RunKind.REGULAR, True),
        (date(2025, 12, 31), 2, RunKind.TERMINATION, False),
        (date(2025, 12, 31), 1, RunKind.TERMINATION, True),
        (None, 2, RunKind.REGULAR, False),
    ],
)
def test_platform_sets_the_month_and_same_month_termination_does_not_pay(
    presented: date | None, month: int, kind: RunKind, expected: bool
) -> None:
    """Two months after December is February, paid on a regular run only."""
    element = _CCNL.parameters.equalisation_elements[0].model_copy(
        update={
            "platform_month": 2,
            "paid_in_month": None,
            "settled_on_termination": True,
            "in_service_month_before": False,
            "in_service_payment_month": False,
        }
    )
    request = _request(date(2020, 1, 1), month=month)
    vars(request.employer)["platform_presented_on"] = presented
    assert _pays(element, request, kind) is expected


def test_second_level_deduction_counts_first_day_and_minimum_service() -> None:
    """June only: 90 / 12 / 2 less 4 / 2 = 1.75; 15 July days are too few."""
    request = studi._request(date(2020, 1, 1), date(2029, 7, 15), month=7)
    vars(request)["weekly_hours"] = WeeklyHours(Decimal(20))
    vars(request.employer)["second_level_elements"] = (
        SecondLevelElement(
            "june",
            Decimal(4),
            SecondLevelAgreement.COMPANY,
            date(2029, 6, 1),
            date(2029, 6, 1),
            ("3",),
        ),
        SecondLevelElement(
            "july", Decimal(12), SecondLevelAgreement.COMPANY, date(2029, 7, 1)
        ),
    )
    element = studi._ELEMENT.model_copy(
        update={"month_min_days": 16, "part_time_proportional": True}
    )
    assert _amount(
        element, request, studi._CCNL, Decimal(1) / 12, RunKind.TERMINATION
    ) == Decimal("1.75")


@pytest.mark.parametrize(
    ("choice", "bargaining", "event_type", "amount"),
    [
        ("cash", date(2027, 1, 1), BonusEvent, 50),
        ("cash", date(2026, 12, 31), None, 0),
        ("welfare", None, WelfareEvent, 70),
        ("not_due", None, None, 0),
    ],
)
def test_settlement_controls_the_payment_event_and_its_amount(
    choice: str,
    bargaining: date | None,
    event_type: type[BonusEvent | WelfareEvent] | None,
    amount: int,
) -> None:
    """Half of 140, less 20 only for cash; 2026 bargaining excludes the award."""
    ccnl = load_ccnl("turismo-federalberghi")
    request = _request(date(2020, 1, 1), year=2027, month=11, part_time=True)
    vars(request).update(
        level_code="4",
        prior_year=PriorYearTaxFacts(pay_above_ccnl=Decimal(20), unpaid_absence_days=0),
    )
    vars(request.employer)["options"] = {"guarantee_element": choice}
    if bargaining is not None:
        vars(request.employer)["second_level_elements"] = (
            SecondLevelElement(
                "bargained", Decimal(1), SecondLevelAgreement.COMPANY, bargaining
            ),
        )
    expected = (
        () if event_type is None else (event_type(date(2027, 11, 1), Decimal(amount)),)
    )
    assert equalisation_outcome(request, ccnl, RunKind.REGULAR).events == expected


def test_the_floor_uses_the_same_part_time_scale_as_the_award() -> None:
    """500/4 less 150 is negative; floor 50 fits under the taper cap 62.50."""
    ccnl = load_ccnl("metalmeccanica-cooperative")
    element = ccnl.parameters.equalisation_elements[0].model_copy(
        update={"part_time_proportional": True}
    )
    request = _request(date(2020, 1, 1), part_time=True)
    vars(request)["prior_year"] = PriorYearTaxFacts(pay_above_ccnl=Decimal(150))
    assert _amount(element, request, ccnl, Decimal("0.5"), RunKind.REGULAR) == Decimal(
        50
    )
