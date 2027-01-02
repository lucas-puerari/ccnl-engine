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

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import (
    InvalidInputError,
    MissingRequiredFactError,
    MissingRuleError,
)
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.hours.rules import (
    TRAVEL_HOURS_UNSTATED,
    hourly_service_daily,
    travel_hours_pay,
    travel_wage,
    unstated_hours,
)
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.travel.hours.models import (
    TravelHourlyService,
)
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_CCNL = load_ccnl("metalmeccanico-federmeccanica")
_DAY = date(2026, 3, 10)
_NONE = Decimal(0)
_MISSING = RuleProvenance(status=ProvenanceStatus.MISSING)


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


@pytest.mark.parametrize(
    ("at_work", "expected"), [(4, 30), (5, 30), (6, 25), (7, 20), (8, 15), (9, 15)]
)
def test_the_first_eight_hours_are_used_up_inside_work_first(
    at_work: int, expected: int
) -> None:
    """Art. 35: 1,733.30 / 173.33 = 10; half after the first eight travel hours."""
    ccnl = load_ccnl("aziende-termali-federterme")
    terms = TravelTerms(
        present(ccnl.work_rules).travel_allowance,
        "ccnl/aziende-termali-federterme",
        hourly=HourlyTerms(
            ccnl=ccnl,
            chain=MonthlyPayChain(Decimal("1733.30"), _NONE, ()),
            level_code="5",
        ),
    )
    trip = _event(
        days=2, travel_hours=Decimal(3), travel_hours_at_work=Decimal(at_work)
    )

    daily = travel_hours_pay(trip, terms, _NONE)

    assert daily == Decimal(expected)
    assert travel_wage(trip, terms, daily) == Decimal(2 * expected)
    assert (
        travel_hours_pay(
            _event(
                outside_municipality=False,
                travel_hours=Decimal(3),
                travel_hours_at_work=Decimal(at_work),
            ),
            terms,
            _NONE,
        )
        == 0
    )


@pytest.mark.parametrize(("daily", "pay"), [("0", "10"), ("0.01", "0")])
def test_a_daily_allowance_absorbs_travel_only_when_positive(
    daily: str, pay: str
) -> None:
    """Where the clause absorbs hours, two hours at 50% of 10 pay only on their own."""
    rules = CcnlTravelAllowance(
        travel_hours_share=Decimal("0.5"), travel_hours_absorbed=True
    )
    terms = TravelTerms(
        rules,
        "x",
        hourly=HourlyTerms(
            ccnl=_CCNL, chain=MonthlyPayChain(Decimal(1730), _NONE, ()), level_code="C3"
        ),
    )

    assert travel_hours_pay(
        _event(travel_hours=Decimal(2)), terms, Decimal(daily)
    ) == Decimal(pay)
    assert travel_wage(_event(), terms, Decimal(pay)) == 0


def test_an_untiered_allowance_does_not_hide_unstated_hours() -> None:
    """Without an exclusion tier, the notice asks even a quadro for the hours."""
    terms = TravelTerms(
        CcnlTravelAllowance(travel_hours_share=Decimal("0.5")),
        "x",
        category=WorkerCategory.QUADRO,
    )

    (issue,) = unstated_hours(_event(), terms, Decimal(40))

    assert (issue.code, issue.blocks) == (TRAVEL_HOURS_UNSTATED, False)
    assert "50%" in issue.message
    assert "TravelAllowanceEvent.travel_hours, 0 for none" in issue.message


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


@pytest.mark.parametrize(
    ("hours", "pay"), [("7.99", "96.73"), ("8", "96.85"), ("8.01", "96.85")]
)
def test_daily_cap_on_paid_travel_hours(hours: str, pay: str) -> None:
    """The cap is per day, with the EDR in the all-allowances hourly quota."""
    ccnl = load_ccnl("materiali-costruzione-lapidei-confapi")
    terms = TravelTerms(
        present(ccnl.work_rules).travel_allowance,
        "ccnl/materiali-costruzione-lapidei-confapi",
        hourly=HourlyTerms(
            ccnl=ccnl,
            level_code="4",
            chain=MonthlyPayChain(
                base=Decimal("2096.25"),
                seniority=Decimal(0),
                allowances=(
                    (
                        next(
                            a
                            for level in ccnl.levels
                            if level.code == "4"
                            for a in level.fixed_allowances
                            if a.code == "EDR"
                        ),
                        Decimal("10.33"),
                    ),
                ),
            ),
        ),
    )
    assert travel_hours_pay(
        _event(days=2, travel_hours=Decimal(hours)), terms, _NONE
    ) == Decimal(pay)


def _from_2026(amount: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(amount)
            ),
        )
    )


def _service(**facts: object) -> Decimal:
    """Pay 1.60 an hour in Italy for the service ``away``, none abroad.

    Returns:
        The amount of each day of the event.
    """
    rules = CcnlTravelAllowance(
        travel_hours_share=Decimal("0.5"),
        hourly_services={
            "away": TravelHourlyService(
                italy=_from_2026("1.60"),
                abroad=_from_2026("2.00"),
                provenance=_MISSING,
            ),
            "domestic": TravelHourlyService(
                italy=_from_2026("1.00"),
                provenance=_MISSING,
            ),
        },
    )
    return hourly_service_daily(_event(**facts), rules, "x")


@pytest.mark.parametrize(
    ("facts", "daily"),
    [
        ({"hourly_service": "away", "mission_hours": Decimal(30)}, "48.00"),
        ({"hourly_service": "away", "mission_hours": Decimal("30.5")}, "48.00"),
        ({"hourly_service": "away", "mission_hours": Decimal("31.5")}, "49.60"),
        ({"hourly_service": "away", "mission_hours": Decimal("30.51")}, "49.60"),
        ({"hourly_service": "away", "mission_hours": Decimal(30), "days": 4}, "12.00"),
        (
            {"hourly_service": "away", "mission_hours": Decimal(30), "abroad": True},
            "60",
        ),
    ],
    ids=["whole", "half-an-hour", "odd-half-an-hour", "over-half", "by-day", "abroad"],
)
def test_a_service_is_paid_by_the_whole_hour(
    facts: dict[str, object], daily: str
) -> None:
    """Mobilità art. 77.2.1: a fraction over thirty minutes is an hour."""
    assert _service(**facts) == Decimal(daily)


def test_a_service_the_ccnl_cannot_price() -> None:
    """An unknown service, one without its hours, one without an amount abroad."""
    with pytest.raises(InvalidInputError) as unknown:
        _service(hourly_service="other", mission_hours=Decimal(3))
    assert str(unknown.value) == (
        "the CCNL pays by the hour these services: away, domestic"
    )
    assert unknown.value.field == "TravelAllowanceEvent.hourly_service"
    assert unknown.value.feature == "travel_allowance"

    with pytest.raises(MissingRequiredFactError) as unstated:
        _service(hourly_service="away")
    assert str(unstated.value) == (
        "the CCNL pays this service by the hour: its hours are not stated"
    )
    assert unstated.value.feature == "travel_allowance"
    assert unstated.value.remediation == "State TravelAllowanceEvent.mission_hours."

    with pytest.raises(MissingRuleError) as abroad:
        _service(hourly_service="domestic", mission_hours=Decimal(3), abroad=True)
    assert abroad.value.detail == "the CCNL states no amount of this service abroad"
    assert (abroad.value.as_of, abroad.value.feature) == (_DAY, "travel_allowance")


def test_a_ccnl_without_hourly_services_names_none() -> None:
    """The error says that the CCNL pays no service by the hour."""
    event = _event(hourly_service="away", mission_hours=Decimal(3))
    rules = CcnlTravelAllowance(travel_hours_share=Decimal("0.5"))

    with pytest.raises(InvalidInputError, match=r"these services: none$"):
        hourly_service_daily(event, rules, "x")


def test_an_hour_before_the_amounts_names_the_ruleset() -> None:
    """A day out of the series is a missing rule of the CCNL."""
    with pytest.raises(MissingRuleError) as error:
        _service(
            hourly_service="away",
            mission_hours=Decimal(3),
            event_date=date(2025, 12, 31),
        )

    assert (error.value.ruleset, error.value.feature) == ("x", "travel_allowance")


def _police(
    day: date = _DAY, **facts: object
) -> tuple[TravelAllowanceEvent, TravelTerms]:
    rules = present(load_ccnl("forze-polizia-ordinamento-civile").work_rules)
    terms = TravelTerms(rules.travel_allowance, "ccnl/police")
    return _event(event_date=day, **facts), terms


@pytest.mark.parametrize(
    ("daily", "hours", "pay"),
    [("0.01", "3", "24"), ("0", "3", "0"), ("9.60", "0", "0"), ("9.60", None, "0")],
)
def test_an_amount_for_the_hours_increases_the_allowance_of_the_day(
    daily: str, hours: str | None, pay: str
) -> None:
    """D.P.R. 51/2009 art. 13 c. 7: 8.00 an hour, not without the allowance."""
    stated = None if hours is None else Decimal(hours)
    event, terms = _police(travel_hours=stated)

    assert travel_hours_pay(event, terms, Decimal(daily)) == Decimal(pay)


def test_the_amount_for_the_hours_is_not_rounded() -> None:
    """Five hours over three days give 40.00 back and not 39.99."""
    event, terms = _police(days=3, travel_hours=Decimal(5) / 3)

    daily = travel_hours_pay(event, terms, Decimal(1))

    assert money(daily) * 3 == Decimal("39.99")
    assert money(daily * 3) == Decimal("40.00")


@pytest.mark.parametrize(("daily", "asked"), [("0", False), ("0.01", True)])
def test_hours_with_an_amount_are_asked_only_with_an_allowance(
    daily: str, *, asked: bool
) -> None:
    """The notice names an amount, since the clause has no share."""
    event, terms = _police()

    notices = unstated_hours(event, terms, Decimal(daily))

    assert [i.message for i in notices] == (
        [
            (
                "the CCNL also pays an amount for each hour of the travel outside the "
                "working hours: the pay of those hours may be missing. State "
                "TravelAllowanceEvent.travel_hours, 0 for none"
            )
        ]
        if asked
        else []
    )


def test_hours_before_the_amount_existed_name_the_rule() -> None:
    """The 8.00 euro start on 1 January 2009."""
    first, terms = _police(date(2009, 1, 1), travel_hours=Decimal(1))
    assert travel_hours_pay(first, terms, Decimal(1)) == Decimal(8)

    before, terms = _police(date(2008, 12, 31), travel_hours=Decimal(1))
    with pytest.raises(MissingRuleError) as error:
        travel_hours_pay(before, terms, Decimal(1))
    assert (error.value.feature, error.value.ruleset) == (
        "travel_allowance",
        "ccnl/police",
    )
