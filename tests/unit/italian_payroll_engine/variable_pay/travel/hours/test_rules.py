"""Who is paid the hours of travel, and how a missing fact is reported.

Federmeccanica art. 7 pays every hour of travel outside the working hours,
but not to the personale direttivo; the level A1 is of it for sure.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.hours.rules import (
    TRAVEL_HOURS_UNSTATED,
    travel_hours_pay,
    travel_wage,
    unstated_hours,
)
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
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


def test_travel_hours_use_the_travel_base_without_seniority() -> None:
    """Assaeroporti G31: 10% of minimo and contingenza, not the gross base."""
    ccnl = load_ccnl("trasporto-aereo-assaeroporti")
    level = next(level for level in ccnl.levels if level.code == "4")
    contingenza = next(a for a in level.fixed_allowances if a.code == "CONTINGENZA")
    chain = MonthlyPayChain(
        base=Decimal("1307.47"),
        seniority=Decimal("27.42"),
        allowances=((contingenza, Decimal("522.19")),),
    )
    terms = TravelTerms(
        present(ccnl.work_rules).travel_allowance,
        "ccnl/trasporto-aereo-assaeroporti",
        hourly=HourlyTerms(ccnl=ccnl, chain=chain, level_code="4"),
    )
    # One hour: (1307.47 + 522.19) / 173 * 10% rounds to 1.06.
    # Including the 27.42 increment would instead round to 1.07.
    expected = Decimal("1.06")

    assert travel_hours_pay(_event(travel_hours=Decimal(1)), terms, _NONE) == expected


def test_legacy_section_resolution_error_names_the_travel_date() -> None:
    """An unknown employer section cannot select the trip's allowance."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    terms = TravelTerms(present(ccnl.work_rules).travel_allowance, "x")

    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(_event(travel_hours=Decimal(1)), terms, _NONE)

    assert error.value.as_of == _DAY


def test_subsector_entitlement_error_names_the_travel_date() -> None:
    """The employer's subsector is required when the allowance is restricted."""
    rules = CcnlTravelAllowance(
        travel_hours_share=Decimal("0.5"), subsectors=("travel_agencies",)
    )
    terms = TravelTerms(rules, "x")

    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(_event(travel_hours=Decimal(1)), terms, _NONE)

    assert error.value.as_of == _DAY


def test_no_hours_pay_when_the_ccnl_has_no_allowance_rule() -> None:
    """Travel terms can exist without a CCNL allowance."""
    assert (
        travel_hours_pay(_event(travel_hours=Decimal(1)), TravelTerms(None, "x"), _NONE)
        == _NONE
    )


def test_a_worker_who_may_be_paid_the_hours_must_state_them() -> None:
    """Level C3 with no allowance of the day: the hours are the whole pay."""
    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(_event(), _terms(), _NONE)

    assert (error.value.as_of, error.value.feature) == (_DAY, "travel_allowance")
    assert error.value.detail == (
        "the CCNL pays the hours of travel: state TravelAllowanceEvent.travel_hours"
    )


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
    assert error.value.remediation == (
        "Pass TravelAllowanceEvent.daily_amount: the engine does not derive it here."
    )


def test_the_whole_pay_span_requires_travel_hours_within_work() -> None:
    """Federterme counts travel within working hours against the first span."""
    ccnl = load_ccnl("aziende-termali-federterme")
    chain = MonthlyPayChain(base=Decimal("1464.11"), seniority=_NONE, allowances=())
    terms = TravelTerms(
        present(ccnl.work_rules).travel_allowance,
        "ccnl/aziende-termali-federterme",
        hourly=HourlyTerms(ccnl=ccnl, chain=chain, level_code="5"),
    )

    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(_event(travel_hours=Decimal(1)), terms, _NONE)

    assert error.value.detail == (
        "the CCNL pays whole the first hours of travel of the day: state "
        "TravelAllowanceEvent.travel_hours_at_work, 0 for none"
    )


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


def test_the_excluded_level_is_not_noticed_and_the_others_are() -> None:
    """A1 is of the personale direttivo for sure; C3 is paid 85% of the hour."""
    quiet = _terms("A1", WorkerCategory.IMPIEGATO)

    assert unstated_hours(_event(), quiet, Decimal(40)) == []
    (issue,) = unstated_hours(_event(), _terms(), Decimal(40))
    assert issue.code == TRAVEL_HOURS_UNSTATED
    assert "85%" in issue.message
    assert issue.blocks is False


def test_tiers_without_a_whole_span_pay_every_hour_at_the_share() -> None:
    """1730 / 173 is 10 an hour; 2 hours at 85% are 17, no hours at work asked."""
    chain = MonthlyPayChain(base=Decimal(1730), seniority=_NONE, allowances=())
    terms = TravelTerms(
        present(_CCNL.work_rules).travel_allowance,
        "ccnl/metalmeccanico-federmeccanica",
        hourly=HourlyTerms(ccnl=_CCNL, chain=chain, level_code="C3"),
    )

    paid = travel_hours_pay(_event(travel_hours=Decimal(2)), terms, _NONE)

    assert paid == Decimal("17.00")
