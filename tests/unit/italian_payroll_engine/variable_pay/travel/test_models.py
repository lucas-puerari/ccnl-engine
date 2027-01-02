"""Travel terms select the contractual tariff and the pay it measures."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

if TYPE_CHECKING:
    from typing import Literal

    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_DAY = date(2026, 3, 10)
_D = Decimal
_BUS = "autoferrotranvieri-internavigatori"
_STAFF = "logistica-trasporto-confetra"
_SHOP = "commercio-confcommercio"


def _clause(slug: str) -> CcnlTravelAllowance:
    """Use a named agreement's own travel allowance clause.

    Returns:
        The travel rule including its sub-sector, role and category choices.
    """
    work = load_ccnl(slug).work_rules
    assert work is not None
    assert work.travel_allowance is not None
    return work.travel_allowance


@pytest.mark.parametrize(
    ("base", "amount"), [("minimum", 1780), ("normal", 1770), ("pay", 1780)]
)
def test_which_monthly_allowances_enter_the_dividend(
    base: Literal["minimum", "normal", "pay"], amount: int
) -> None:
    """Include cash only on the minimum; leave the car out of full pay."""
    terms = TravelTerms(
        None,
        "monthly",
        monthly_minimum=_D(1730),
        monthly_normal=_D(1770),
        monthly_pay=_D(1880),
        pay_parts=(("cash", _D(50)), ("car", _D(100))),
    )
    share = TravelDailyShare(
        rate=_D("0.10"),
        base=base,
        included=("cash",) if base == "minimum" else (),
        excluded=("car",) if base == "pay" else (),
    )
    assert terms.share_base(share, _DAY) == _D(amount)


def test_ance_uses_the_hourly_divisor_for_an_operaio_travel_share() -> None:
    """The art. 21 day-trip share of €1730 / 173 is based on a €10 hour."""
    slug = "edilizia-ance"
    rules = _clause(slug)
    terms = TravelTerms(
        rules,
        slug,
        category=WorkerCategory.OPERAIO,
        hourly=HourlyTerms(
            ccnl=load_ccnl(slug), chain=MonthlyPayChain(_D(1730), _D(0), ())
        ),
    )
    resolved = terms.resolved(_DAY)
    assert resolved is not None
    assert resolved.daily_share is not None
    assert resolved.daily_share.base == "hourly"
    assert terms.share_base(resolved.daily_share, _DAY) == _D(10)


def test_hourly_share_uses_premium_base_without_individual_element() -> None:
    """Commercio excludes the individual element from the premium base."""
    element = Allowance(
        code="superminimo",
        description="individual element",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=_D(168)),
            )
        ),
        individual=True,
    )
    chain = MonthlyPayChain(_D(1500), _D(50), ((element, _D(168)),))
    terms = TravelTerms(
        None, _SHOP, hourly=HourlyTerms(ccnl=load_ccnl(_SHOP), chain=chain)
    )
    share = TravelDailyShare(
        rate=_D("0.1"),
        base="hourly",
        divisor=_D(1),
        day_trip_hour_divisor=_D(1),
        day_trip_hour_rate=_D(1),
    )
    assert terms.share_base(share, _DAY) == _D(1550) / _D(168)


def test_anav_category_override_does_not_replace_the_road_table() -> None:
    """ANAV clerks use a mission-duration table, not ANAV drivers or ASSTRA."""
    rules = _clause(_BUS)
    clerk = TravelTerms(
        rules, _BUS, subsector="anav", category=WorkerCategory.IMPIEGATO
    )
    driver = TravelTerms(rules, _BUS, subsector="anav", category=WorkerCategory.OPERAIO)
    road = TravelTerms(rules, _BUS, category=WorkerCategory.IMPIEGATO)
    assert (
        clerk.resolved(_DAY)
        is rules.by_subsector["anav"].by_category[WorkerCategory.IMPIEGATO]
    )
    assert driver.resolved(_DAY) is rules.by_subsector["anav"]
    assert road.resolved(_DAY) is rules


@pytest.mark.parametrize(
    ("slug", "subsector", "method", "words", "detail"),
    [
        (
            _BUS,
            "anav",
            "resolved",
            "by category: state the category",
            "the CCNL pays the trasferta by category: state the category",
        ),
        (
            _STAFF,
            None,
            "entitled",
            "some roles only: state them",
            "the CCNL pays the trasferta to some roles only: state them",
        ),
    ],
)
def test_gated_travel_tariff_refuses_the_missing_fact(
    slug: str,
    subsector: str | None,
    method: str,
    words: str,
    detail: str,
) -> None:
    """ANAV needs the worker category; Logistica needs the affiancato role."""
    rule = _clause(slug)
    terms = TravelTerms(rule, slug, subsector=subsector, legacy=False)
    check = (
        partial(terms.resolved, _DAY)
        if method == "resolved"
        else partial(terms.entitled, rule, _DAY)
    )
    with pytest.raises(MissingRuleError, match=words) as caught:
        check()
    assert caught.value.detail == detail
    assert caught.value.feature == "travel_allowance"
    assert caught.value.as_of == _DAY


def test_a_trip_cannot_pick_between_two_held_role_tariffs() -> None:
    """Commercio transport roles both have a tariff; the trip must choose one."""
    rules = _clause(_SHOP)
    roles = frozenset({"trasporto_mobili", "trasporto_merci"})
    with pytest.raises(
        InvalidInputError,
        match=r"\(trasporto_merci, trasporto_mobili\): state the one of the trip",
    ) as caught:
        TravelTerms(rules, _SHOP, roles=roles).resolved(_DAY)
    assert caught.value.field == "Employment.roles"
    assert caught.value.feature == "travel_allowance"
    for role in roles:
        assert (
            TravelTerms(rules, _SHOP, roles=frozenset({role})).resolved(_DAY)
            is rules.by_role[role]
        )


def test_an_excluded_logistics_level_earns_neither_daily_nor_night_allowance() -> None:
    """Art. 16 attaches the night amount to a payable trasferta; I110 has none."""
    slug = "logistica-trasporto-confetra-viaggiante"
    rule = _clause(slug)
    terms = TravelTerms(rule, slug, hourly=HourlyTerms(level_code="I110"))
    event = TravelAllowanceEvent(
        _DAY, days=1, outside_municipality=True, meals_lodging="none", overnight=True
    )
    assert terms.night(event) == _D(0)
    assert not terms.entitled(rule, _DAY)
    assert TravelTerms(rule, slug, hourly=HourlyTerms(level_code="C3")).entitled(
        rule, _DAY
    )


@pytest.mark.parametrize(
    ("level", "roles", "expected"),
    [
        ("OV1", frozenset({"sales"}), False),
        ("OV1", frozenset({"other"}), True),
        ("other", frozenset({"sales"}), True),
    ],
)
def test_agreed_diaria_excludes_only_its_level_and_role(
    level: str, roles: frozenset[str], expected: bool
) -> None:
    """An individual agreement replaces the CCNL diaria only for its holders."""
    rules = _clause(_SHOP)
    assert rules.agreed_diaria is not None
    agreed = rules.agreed_diaria.model_copy(update={"role": "sales"})
    rules = rules.model_copy(update={"agreed_diaria": agreed})
    terms = TravelTerms(rules, _SHOP, roles=roles, hourly=HourlyTerms(level_code=level))
    assert terms.entitled(rules, _DAY) is expected


@pytest.mark.parametrize(
    ("roles", "expected"),
    [(frozenset({"driver"}), True), (frozenset({"other"}), False)],
)
def test_allowance_restricted_to_named_roles(
    roles: frozenset[str], expected: bool
) -> None:
    """Only a worker holding a listed role earns the allowance."""
    rules = _clause(_SHOP).model_copy(
        update={"roles": ("driver",), "agreed_diaria": None}
    )
    assert TravelTerms(rules, _SHOP, roles=roles).entitled(rules, _DAY) is expected


def test_unlisted_subsector_keeps_default_allowance() -> None:
    """A subsector without an override uses the general tariff."""
    rules = _clause(_BUS)
    assert TravelTerms(rules, _BUS, subsector="other").resolved(_DAY) is rules


def test_no_rule_has_no_night_allowance() -> None:
    """A trip with no CCNL allowance earns no night amount."""
    event = TravelAllowanceEvent(
        _DAY, days=1, outside_municipality=True, meals_lodging="none", overnight=True
    )
    assert TravelTerms(None, _SHOP).night(event) == _D(0)


def test_missing_hourly_base_reports_date_and_feature() -> None:
    """An hourly share requires an hourly base on the travel date."""
    share = TravelDailyShare(
        rate=_D("0.1"),
        base="hourly",
        divisor=_D(1),
        day_trip_hour_divisor=_D(1),
        day_trip_hour_rate=_D(1),
    )
    with pytest.raises(MissingRuleError) as caught:
        TravelTerms(None, _SHOP).share_base(share, _DAY)
    assert caught.value.detail == (
        "the CCNL pays the trasferta on the hour, which the run cannot derive"
    )
    assert caught.value.as_of == _DAY
    assert caught.value.feature == "travel_allowance"


@pytest.mark.parametrize("legacy", [True, False])
def test_legacy_section_selects_its_own_tariff(legacy: bool) -> None:
    """The section's own tariff applies only to its employers."""
    other = _clause(_BUS)
    rules = _clause(_SHOP).model_copy(update={"legacy_section": other})
    assert TravelTerms(rules, _SHOP, legacy=legacy).resolved(_DAY) is (
        other if legacy else rules
    )


def test_a_separate_legacy_tariff_requires_the_employers_section() -> None:
    """The engine cannot choose a default when the legacy section has its own tariff."""
    rules = _clause(_SHOP).model_copy(update={"legacy_section": _clause(_BUS)})
    with pytest.raises(MissingRuleError) as caught:
        TravelTerms(rules, _SHOP).resolved(_DAY)
    assert caught.value.detail == (
        "the CCNL pays the trasferta of its legacy section apart: "
        "state EmployerProfile.legacy_section_applicable"
    )
    assert caught.value.feature == "travel_allowance"
    assert caught.value.as_of == _DAY


def test_absent_rules_resolve_to_none_even_with_subsector() -> None:
    """A subsector cannot select a tariff without an allowance."""
    assert TravelTerms(None, _SHOP, subsector="other").resolved(_DAY) is None


@pytest.mark.parametrize(
    ("gate", "detail"),
    [
        ("categories", "the CCNL pays the trasferta to some categories only: state it"),
        (
            "subsectors",
            (
                "the CCNL pays the trasferta to the employers of some "
                "sub-sectors only: state EmployerProfile.subsector"
            ),
        ),
    ],
)
def test_missing_eligibility_fact_names_the_feature(gate: str, detail: str) -> None:
    """A missing category or sector reports the travel feature and date."""
    values = (WorkerCategory.OPERAIO,) if gate == "categories" else ("travel",)
    rules = _clause(_SHOP).model_copy(update={gate: values, "agreed_diaria": None})
    with pytest.raises(MissingRuleError) as caught:
        TravelTerms(rules, _SHOP).entitled(rules, _DAY)
    assert caught.value.detail == detail
    assert caught.value.feature == "travel_allowance"
    assert caught.value.as_of == _DAY


def test_underived_hourly_share_reports_requested_field() -> None:
    """An underived hourly rate identifies the travel event field."""
    rules = _clause("edilizia-ance").by_category[WorkerCategory.OPERAIO]
    share = rules.daily_share
    assert share is not None
    with pytest.raises(MissingRuleError) as caught:
        TravelTerms(None, _SHOP, hourly=HourlyTerms()).share_base(share, _DAY)
    assert caught.value.feature == "travel_allowance"
    assert "TravelAllowanceEvent.daily_amount" in str(caught.value)
