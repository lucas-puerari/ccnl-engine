"""Who is paid the hours of travel, and how a missing fact is reported.

Federmeccanica art. 7 pays every hour of travel outside the working hours,
but not to the personale direttivo; the level A1 is of it for sure.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.hours.rules import (
    travel_hours_pay,
    travel_wage,
    unstated_hours,
)
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_CCNL = load_ccnl("metalmeccanico-federmeccanica")
_DAY = date(2026, 3, 10)
_NONE = Decimal(0)


def _event(**facts: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 1,
        "outside_municipality": True,
        "meals_lodging": "none",
        **facts,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _terms(
    level: str | None = "C3",
    category: WorkerCategory = WorkerCategory.OPERAIO,
    roles: frozenset[str] = frozenset(),
) -> TravelTerms:
    return TravelTerms(
        present(_CCNL.work_rules).travel_allowance,
        "x",
        category=category,
        roles=roles,
        hourly=None if level is None else HourlyTerms(ccnl=_CCNL, level_code=level),
    )


def test_a_worker_who_may_be_paid_the_hours_must_state_them() -> None:
    """Level C3 with no allowance of the day: the hours are the whole pay."""
    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(_event(), _terms(), _NONE)

    assert (error.value.as_of, error.value.feature) == (_DAY, "travel_allowance")
    assert str(error.value).endswith("state TravelAllowanceEvent.travel_hours")


def test_hours_without_an_hourly_base_ask_the_amount_of_the_day() -> None:
    """The hours are stated: only the amount of the day is left to state."""
    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(_event(travel_hours=Decimal(2)), _terms(None), _NONE)

    assert str(error.value).endswith("state TravelAllowanceEvent.daily_amount")


@pytest.mark.parametrize(
    "terms",
    [
        pytest.param(_terms("A1", WorkerCategory.IMPIEGATO), id="quiet-level"),
        pytest.param(_terms(None, WorkerCategory.QUADRO), id="quadro"),
    ],
)
def test_the_excluded_personnel_need_not_state_hours(terms: TravelTerms) -> None:
    """Nothing is due and nothing is asked."""
    assert travel_hours_pay(_event(), terms, _NONE) == _NONE


def test_the_role_left_out_is_paid_no_hours() -> None:
    """Two hours stated by the personale direttivo."""
    terms = _terms(
        "A1", WorkerCategory.QUADRO, roles=frozenset({"personale_direttivo"})
    )

    assert travel_hours_pay(_event(travel_hours=Decimal(2)), terms, _NONE) == _NONE


def test_a_stated_amount_of_the_day_holds_the_hours() -> None:
    """The caller's 50 a day is the whole pay."""
    event = _event(daily_amount=Decimal(50), travel_hours=Decimal(2))

    assert travel_hours_pay(event, _terms(), _NONE) == _NONE


def test_hours_without_a_pay_to_take_the_hour_from_name_the_capability() -> None:
    """No pay chain: the hourly base cannot be derived."""
    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(_event(travel_hours=Decimal(2)), _terms(), _NONE)

    assert error.value.feature == "travel_allowance"


def test_the_notice_of_unstated_hours_is_about_the_allowance() -> None:
    """The allowance is paid, the hours may be missing."""
    (issue,) = unstated_hours(_event(), _terms(), Decimal(40))

    assert issue.capability == "travel_allowance"


def test_the_wage_of_the_hours_names_the_day_of_a_missing_fact() -> None:
    """A CCNL with a legacy section needs to know whether the employer is one."""
    rules = cast("CcnlTravelAllowance", SimpleNamespace(legacy_section=object()))

    with pytest.raises(MissingRuleError) as error:
        travel_wage(_event(), TravelTerms(rules, "x"), _NONE)

    assert error.value.as_of == _DAY
