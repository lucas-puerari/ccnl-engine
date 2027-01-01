"""Travel terms select the contractual tariff and the pay it measures."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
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
    ("slug", "subsector", "method", "words"),
    [
        (_BUS, "anav", "resolved", "by category: state the category"),
        (_STAFF, None, "entitled", "some roles only: state them"),
    ],
)
def test_gated_travel_tariff_refuses_the_missing_fact(
    slug: str,
    subsector: str | None,
    method: str,
    words: str,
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
