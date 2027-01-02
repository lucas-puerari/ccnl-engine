"""Which days of a trasferta are paid and what of them enters the TFR base."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.rules import (
    band_daily_amount,
    capped,
    discounted_daily,
    divided_band,
    frozen_rises,
    reduced_daily_amount,
    tfr_part,
    unstated_duration,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_DAY = date(2026, 3, 10)
_RATE = Decimal(50)


def _event(**facts: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 5,
        "outside_municipality": True,
        "meals_lodging": "none",
        **facts,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _rules(ccnl_id: str) -> CcnlTravelAllowance:
    return present(present(load_ccnl(ccnl_id).work_rules).travel_allowance)


def _agreed(ccnl_id: str, level: str, role: str | None = None) -> TravelTerms:
    return TravelTerms(
        _rules(ccnl_id),
        ccnl_id,
        roles=frozenset({role} if role else ()),
        hourly=HourlyTerms(level_code=level),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "role", "gross", "taxable", "part"),
    [
        pytest.param(
            "commercio-confcommercio",
            "OV1",
            None,
            "100",
            "53.52",
            ("above_exempt", "53.52"),
            id="taxable-larger",
        ),
        pytest.param(
            "commercio-confcommercio",
            "OV1",
            None,
            "80",
            "33.52",
            ("agreed_share", "40.00"),
            id="share-larger",
        ),
        pytest.param(
            "chimica-farmaceutica-federchimica",
            "E4",
            "operatore_vendita",
            "100",
            "53.52",
            ("agreed_share", "50.00"),
            id="trasferta-out-of-the-tfr",
        ),
    ],
)
def test_the_tfr_part_of_an_agreed_diaria(
    ccnl_id: str,
    level: str,
    role: str | None,
    gross: str,
    taxable: str,
    part: tuple[str, str],
) -> None:
    """A day over the 46.48 cap: half is pay, the taxable part counts when larger."""
    terms = _agreed(ccnl_id, level, role)

    assert tfr_part(_event(days=1), terms, Decimal(gross), Decimal(taxable)) == (
        part[0],
        Decimal(part[1]),
    )


@pytest.mark.parametrize(("over_two_months", "daily"), [(False, 20), (True, 10)])
def test_two_month_mission_discount_replaces_the_one_month_discount(
    over_two_months: bool, daily: int
) -> None:
    """Unimatica art. 47: €30 less one third is €20; less two thirds is €10."""
    rules = _rules("informatica-pmi-unimatica")
    event = _event(mission_over_month=True, mission_over_two_months=over_two_months)

    assert discounted_daily(event, rules, Decimal(30)) == Decimal(daily)


def test_a_ccnl_that_puts_the_travel_hours_in_the_tfr() -> None:
    """3.00 of travel hours a day for 5 days, whatever the allowance."""
    rules = _rules("laterizi-industria-f021").model_copy(
        update={"tfr_base": "travel_hours"}
    )
    terms = TravelTerms(rules, "x")

    assert tfr_part(_event(), terms, Decimal(100), Decimal(80), Decimal(3)) == (
        "travel_hours",
        Decimal("15.00"),
    )


@pytest.mark.parametrize(
    "ccnl_id",
    [pytest.param(None, id="no-ccnl"), "studi-professionali-confprofessioni"],
)
def test_an_unstated_tfr_base_reports_the_trip_date_and_how_to_supply_it(
    ccnl_id: str | None,
) -> None:
    """Without a TFR choice on the event or in the CCNL, ask for one."""
    terms = None if ccnl_id is None else TravelTerms(_rules(ccnl_id), ccnl_id)
    event = _event(days=1, daily_amount=_RATE)

    with pytest.raises(MissingRuleError) as caught:
        tfr_part(event, terms, _RATE, Decimal("3.52"))

    assert caught.value.as_of == event.event_date
    assert caught.value.feature == "travel_allowance"
    assert caught.value.remediation == "Pass TravelAllowanceEvent.tfr_base."


@pytest.mark.parametrize(
    ("share", "overnight", "dormitory", "expected"),
    [
        ("0", None, False, "0"),
        ("0", True, True, "0"),
        ("0.15", False, False, "7.99"),
        ("0.15", True, False, "29.29"),
        ("0.50", False, True, "26.63"),
        ("0.50", True, False, "47.93"),
        ("0.50", True, True, "31.95"),
    ],
)
def test_asstra_adds_the_overnight_share_only_to_a_positive_diaria(
    share: str,
    overnight: bool | None,
    expected: str,
    *,
    dormitory: bool,
) -> None:
    """Art. 20 cc. 4, 11: 1597.65 / 30 times the band plus 40% or 10% at night."""
    rule = _rules("autoferrotranvieri-internavigatori")
    event = _event(days=1, overnight=overnight, company_dormitory=dormitory)
    assert divided_band(event, rule, Decimal(share), Decimal("1597.65")) == Decimal(
        expected
    )


def test_a_dormitory_does_not_change_the_rate_without_a_special_share() -> None:
    """Without a contractual dormitory share the event keeps the ordinary rate."""
    rule = _rules("autoferrotranvieri-internavigatori").model_copy(
        update={"dormitory_overnight_share": None}
    )
    event = _event(days=1, overnight=True, company_dormitory=True)

    assert divided_band(event, rule, Decimal("0.50"), Decimal("1597.65")) == Decimal(
        "47.93"
    )


def test_an_asstra_diaria_with_no_overnight_fact_is_unpriced() -> None:
    """Art. 20 c. 4: a payable day without the night fact has no final price."""
    rule = _rules("autoferrotranvieri-internavigatori")
    event = _event(days=1, overnight=None)
    with pytest.raises(
        MissingRuleError, match=r"state TravelAllowanceEvent\.overnight"
    ) as caught:
        divided_band(event, rule, Decimal("0.15"), Decimal("1597.65"))
    assert caught.value.as_of == _DAY
    assert caught.value.feature == "travel_allowance"


@pytest.mark.parametrize(
    ("previous", "divided_days", "daily"), [(9, 1, 50), (10, 2, 0), (11, 2, 0)]
)
def test_an_all_sick_trip_after_the_tenth_day_has_no_diaria(
    previous: int, divided_days: int, daily: int
) -> None:
    """Federmeccanica: only the first ten sick days count; zero when none remains."""
    event = _event(days=2, sick_days_before=previous, sick_days=2)
    paid, rate = capped(event, _mechanics(), _RATE)
    assert (paid.days, rate) == (divided_days, Decimal(daily))
    assert paid.sick_days == divided_days


def _sick(before: int, days: int) -> TravelAllowanceEvent:
    return _event(sick_days_before=before, sick_days=days)


def _mechanics() -> TravelTerms:
    return TravelTerms(_rules("metalmeccanico-federmeccanica"), "x")


def test_days_of_illness_within_the_ten_are_paid() -> None:
    """Two days of illness, none before."""
    event = _sick(0, 2)
    paid, daily = capped(event, _mechanics(), _RATE)

    assert paid == event
    assert daily == _RATE


def test_the_eleventh_day_of_illness_is_not_paid() -> None:
    """Nine paid before and two now: one of the two is past the ten."""
    paid, daily = capped(_sick(9, 2), _mechanics(), _RATE)

    assert (paid.days, paid.sick_days, daily) == (4, 1, _RATE)


def test_days_that_exactly_fill_the_month_are_left_as_they_are() -> None:
    """Ten days under a cap of ten: the event is not touched."""
    ccnl_id = "comunicazione-artigianato-confartigianato"
    event = _event(days=10)
    paid, daily = capped(event, TravelTerms(_rules(ccnl_id), ccnl_id), _RATE)

    assert paid is event
    assert daily == _RATE


@pytest.mark.parametrize(
    ("used", "remaining", "expected"), [(9, 1, 50), (10, 2, 0), (11, 2, 0)]
)
def test_earlier_travel_in_the_month_can_exhaust_the_cap(
    used: int,
    remaining: int,
    expected: int,
) -> None:
    """Comunicazione art. 53: a two-day trip can take only unused days of ten."""
    slug = "comunicazione-artigianato-confartigianato"
    earlier = _event(event_date=date(2026, 3, 1), days=used)
    event = _event(event_date=date(2026, 3, 20), days=2, sick_days=2)
    paid, rate = capped(
        event, TravelTerms(_rules(slug), slug, events=(earlier, event)), _RATE
    )
    # Without any quota left, the original trip is retained with a zero rate.
    assert (paid.days, rate) == (remaining, Decimal(expected))
    assert paid.sick_days == remaining


def test_a_stated_daily_amount_bypasses_the_ccnl_monthly_cap() -> None:
    """The ten-day limit is for a CCNL amount, not the caller's agreed rate."""
    slug = "comunicazione-artigianato-confartigianato"
    earlier = _event(event_date=date(2026, 3, 1), days=10)
    event = _event(days=2, daily_amount=Decimal(50))

    paid, rate = capped(
        event, TravelTerms(_rules(slug), slug, events=(earlier, event)), _RATE
    )

    assert (paid.days, rate) == (2, Decimal(50))


def test_a_missing_fact_of_the_employer_names_the_day_of_the_event() -> None:
    """A CCNL with a legacy section needs to know whether the employer is one."""
    rules = cast("CcnlTravelAllowance", SimpleNamespace(legacy_section=object()))

    with pytest.raises(MissingRuleError) as error:
        capped(_event(), TravelTerms(rules, "x"), _RATE)

    assert error.value.as_of == _DAY


@pytest.mark.parametrize(
    ("contract", "facts", "daily", "expected"),
    [
        ("vigilanza-privata-federdat-gpg", {}, "15.45", True),
        ("vigilanza-privata-federdat-gpg", {}, "0", False),
        (
            "vigilanza-privata-federdat-gpg",
            {"mission_hours": Decimal(9)},
            "15.45",
            False,
        ),
        (
            "vigilanza-privata-federdat-gpg",
            {"daily_amount": Decimal("15.45")},
            "15.45",
            False,
        ),
        ("materiali-costruzione-lapidei-confapi", {}, "15.45", False),
        ("metalmeccanico-federmeccanica", {}, "15.45", False),
        (None, {}, "15.45", False),
    ],
)
def test_notice_for_assuming_a_mission_exceeded_the_day(
    contract: str | None, facts: dict[str, object], daily: str, expected: bool
) -> None:
    """Warn only on a paid contractual allowance that assumes a duration."""
    terms = None if contract is None else TravelTerms(_rules(contract), contract)
    notices = unstated_duration(_event(**facts), terms, Decimal(daily))
    notice = CalculationIssue(
        code="travel_mission_duration_unstated",
        capability="travel_allowance",
        message=(
            "The travel allowance assumes the mission exceeded the contractual "
            "day. State TravelAllowanceEvent.mission_hours to check it."
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
    assert notices == ([notice] if expected else [])


@pytest.mark.parametrize(
    ("ccnl_id", "level", "hourly", "rises"),
    [
        ("autoferrotranvieri-internavigatori", "140", None, "200.00"),
        (
            "autoferrotranvieri-internavigatori",
            "140",
            HourlyTerms(day_share=Decimal("0.5")),
            "100.00",
        ),
        ("autoferrotranvieri-internavigatori", None, None, "0"),
        ("fiori-recisi-ancef", "1", None, "0"),
    ],
    ids=["full-time", "half-time", "no-level", "no-freeze"],
)
def test_the_rises_a_frozen_diaria_leaves_out(
    ccnl_id: str, level: str | None, hourly: HourlyTerms | None, rises: str
) -> None:
    """250 euro at 175 from March 2025: 200 at 140, half of it at half time."""
    rules = _rules(ccnl_id)
    terms = TravelTerms(rules, ccnl_id, hourly=hourly, level_code=level)

    assert frozen_rises(_event(), rules, terms) == Decimal(rises)


def test_a_frozen_diaria_is_a_share_of_the_pay_without_the_rises() -> None:
    """(1,700.00 - 200.00) / 30 x 50%: 25.00."""
    ccnl_id = "autoferrotranvieri-internavigatori"
    rules = _rules(ccnl_id)
    terms = TravelTerms(
        rules, ccnl_id, monthly_pay=Decimal("1700.00"), level_code="140"
    )
    event = _event(days=1, hours_away=Decimal(13), overnight=False)

    assert band_daily_amount(event, rules, terms) == Decimal("25.00")


@pytest.mark.parametrize(
    ("subsector", "mode", "hours", "night", "amount"),
    [
        (None, "continuous", "6", False, "5.10"),
        (None, "continuous", "10.01", True, "33.60"),
        (None, "non_continuous", "10", False, "0.00"),
        (None, "non_continuous", "14", True, "27.37"),
        (None, "non_continuous", "14.01", False, "13.60"),
        ("anav", "continuous", "14", False, "0.00"),
    ],
)
def test_reduced_bands_use_current_pay_but_the_night_uses_frozen_pay(
    subsector: str | None, mode: str, hours: str, *, night: bool, amount: str
) -> None:
    """Use full-time 1,700/30 for the band and 1,500/30 for 40% at night."""
    ccnl_id = "autoferrotranvieri-internavigatori"
    rules = _rules(ccnl_id)
    terms = TravelTerms(
        rules,
        ccnl_id,
        monthly_pay=Decimal(850),
        level_code="140",
        full_time_pay_parts=(("base", Decimal(1700)), ("EDR_2024", Decimal(30))),
        hourly=HourlyTerms(day_share=Decimal("0.5")),
        subsector=subsector,
        category=WorkerCategory.OPERAIO,
    )
    event = _event(hours_away=Decimal(hours), reduced_diaria=mode, overnight=night)

    assert reduced_daily_amount(event, present(terms.resolved(_DAY)), terms) == Decimal(
        amount
    )


def test_a_reduced_diaria_without_an_overnight_rate_has_no_night_quota() -> None:
    """An absent night rate adds zero; a missing divisor has unit value."""
    ccnl_id = "autoferrotranvieri-internavigatori"
    rules = _rules(ccnl_id).model_copy(
        update={"overnight_share": None, "bands_divisor": None}
    )
    event = _event(hours_away=Decimal(6), reduced_diaria="continuous", overnight=True)
    terms = TravelTerms(rules, ccnl_id, monthly_pay=Decimal(100))

    assert reduced_daily_amount(event, rules, terms) == Decimal("9.00")
