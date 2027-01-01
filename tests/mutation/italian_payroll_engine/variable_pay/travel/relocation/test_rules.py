"""The diaria of a transfer: the family's diarie and art. 51 c. 7 TUIR.

Commercio level 4, March 2026: the art. 183 diaria with a night away is
137.05.  Art. 186 b) 4 pays it for the worker and each dependant, three
fifths (82.23) for each dependent child.  Art. 51 c. 7 TUIR leaves half of
a transfer allowance out of the income, up to 1,549.37 a year in Italy and
4,648.11 abroad.
"""

from __future__ import annotations

from decimal import Decimal
from functools import partial
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.relocation.rules import (
    RelocationAssessment,
    _months_paid,
    family_daily,
    relocated,
    relocation_assessment,
)
from italian_payroll_engine.working_time.travel.relocation.models import (
    RelocationMonths,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.variable_pay.models import TravelAllowanceRules
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_COMMERCIO = ("commercio-confcommercio", "4")


def _move(result: PeriodResult) -> tuple[TravelAllowanceItem, str, Decimal]:
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance"
        and d.reason_code != "caller_supplied_amount"
    )
    daily = decision.inputs["daily_amount"]
    assert isinstance(daily, Decimal)
    return item, decision.reason_code, daily


@pytest.mark.parametrize(
    ("changes", "daily", "gross", "exempt"),
    [
        ({}, "137.05", "274.10", "137.05"),
        ({"dependants": 1}, "274.10", "548.20", "274.10"),
        ({"dependent_children": 1}, "219.28", "438.56", "219.28"),
        ({"dependants": 1, "dependent_children": 2}, "438.56", "877.12", "438.56"),
        ({"overnight": False, "dependent_children": 1}, "146.19", "292.38", "146.19"),
    ],
    ids=["alone", "spouse", "child", "family", "no-night"],
)
def test_the_family_diarie_half_exempt(
    changes: dict[str, object], daily: str, gross: str, exempt: str
) -> None:
    """One diaria a person, 3/5 a child, half of the total exempt."""
    item, reason, paid = _move(_run(_trip(relocation=True, **changes), ccnl=_COMMERCIO))

    assert (paid, item.amount, item.exempt_amount) == (
        Decimal(daily),
        Decimal(gross),
        Decimal(exempt),
    )
    assert item.taxable_amount == item.amount - item.exempt_amount
    assert reason == "relocation_within_cap"


@pytest.mark.parametrize(
    ("changes", "exempt", "reason"),
    [
        ({"days": 15, "dependants": 1}, "1549.37", "relocation_above_cap"),
        (
            {"days": 15, "dependants": 1, "abroad": True},
            "2055.75",
            "relocation_within_cap",
        ),
        ({"relocation_exempt_used": Decimal(1500)}, "49.37", "relocation_above_cap"),
        (
            {"relocation_exempt_used": Decimal("1549.37")},
            "0.00",
            "relocation_above_cap",
        ),
        ({"relocation_exempt_used": Decimal(2000)}, "0.00", "relocation_above_cap"),
    ],
    ids=["italy-cap", "abroad", "used", "used-up", "beyond"],
)
def test_the_yearly_total(changes: dict[str, object], exempt: str, reason: str) -> None:
    """The exempt half stops at the yearly total left for the transfer."""
    item, got, _ = _move(_run(_trip(relocation=True, **changes), ccnl=_COMMERCIO))

    assert item.exempt_amount == Decimal(exempt)
    assert got == reason


def test_a_trasferta_keeps_the_daily_cap() -> None:
    """Without the flag the diaria is a trasferta: 46.48 a day exempt."""
    item, reason, _ = _move(_run(_trip(), ccnl=_COMMERCIO))

    assert item.exempt_amount == Decimal("92.96")
    assert reason == "above_cap"


def test_a_ccnl_without_a_family_diaria_rejects_dependants() -> None:
    """Federmeccanica states no diaria for the family of a transfer."""
    event = _trip(relocation=True, dependants=1, daily_amount=Decimal(60))
    with pytest.raises(MissingRuleError, match="for the family"):
        _run(event)


def test_a_tax_year_without_the_transfer_exemption_is_missing() -> None:
    """Without the art. 51 c. 7 TUIR record a transfer cannot be taxed."""
    rules = load_variable_pay_rules(2026).travel_allowance.model_copy(
        update={"relocation": None}
    )
    event = _trip(relocation=True)
    with pytest.raises(MissingRuleError) as error:
        relocation_assessment(event, rules, 2026, Decimal(60), None)

    assert error.value.detail == (
        "the tax year states no exempt part of a transfer allowance"
    )


def test_a_caller_amount_alone_is_half_exempt() -> None:
    """A stated diaria without dependants needs no CCNL family rule."""
    item, _, _ = _move(_run(_trip(relocation=True, daily_amount=Decimal(60))))

    assert (item.amount, item.exempt_amount) == (Decimal("120.00"), Decimal("60.00"))


@pytest.mark.parametrize(
    "changes",
    [
        {"dependants": 1},
        {"dependent_children": 1},
        {"relocation_exempt_used": Decimal(1)},
    ],
    ids=["dependants", "children", "used"],
)
def test_family_facts_need_a_transfer(changes: dict[str, object]) -> None:
    """The family and the used exemption belong to a transfer only."""
    with pytest.raises(InvalidInputError, match="facts of a transfer"):
        _trip(**changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"relocation": True, "dependants": -1},
        {"relocation": True, "dependent_children": 21},
        {"relocation": True, "relocation_exempt_used": Decimal(-1)},
        {"relocation": "yes"},
    ],
    ids=["negative", "too-many", "negative-used", "not-bool"],
)
def test_invalid_transfer_facts(changes: dict[str, object]) -> None:
    """Counts within 0-20, the used exemption not negative, a bool flag."""
    with pytest.raises(InvalidInputError):
        _trip(**changes)


@pytest.mark.parametrize(
    ("counted", "amount"), [(True, "600.00"), (False, "500.00")], ids=["in", "out"]
)
def test_the_superminimo_in_the_months_of_a_transfer(
    counted: bool, amount: str
) -> None:
    """Half of 1,000 a month, with 200 of superminimo where the clause counts it."""
    clause = RelocationMonths(
        family=Decimal(1),
        alone=Decimal("0.5"),
        lodged_share=Decimal("0.5"),
        superminimi=counted,
    )
    terms = TravelTerms(None, "x", monthly_pay=Decimal(1000), superminimi=Decimal(200))
    event = _trip(relocation=True)

    assert _months_paid(event, clause, terms).daily_amount == Decimal(amount)


def test_the_months_include_the_hours_of_each_moving_family_member() -> None:
    """One month plus 40 hours each for an adult and a child: 1730 + 2 x 400."""
    clause = RelocationMonths(
        alone=Decimal("0.5"),
        family=Decimal(1),
        member_hours=Decimal(40),
        divisor=Decimal(173),
    )
    terms = TravelTerms(None, "test", monthly_pay=Decimal(1730))
    event = _trip(relocation=True, dependants=1, dependent_children=1)

    assert _months_paid(event, clause, terms).daily_amount == Decimal("2530.00")


def _rules_2026() -> TravelAllowanceRules:
    return load_variable_pay_rules(2026).travel_allowance


def test_a_transfer_exactly_at_the_remaining_cap_is_within_it() -> None:
    """Half of 2 x 60 uses exactly the 60 left from the domestic cap."""
    rules = _rules_2026()
    event = _trip(relocation=True, relocation_exempt_used=Decimal("1489.37"))
    assessment = relocation_assessment(event, rules, 2026, Decimal(60), None)

    assert assessment.decision().reason_code == "relocation_within_cap"


def test_the_transfer_decision_cites_the_exemption_rule() -> None:
    """The decision cites the source of the transfer exemption, not the daily cap."""
    rules = _rules_2026()
    assert rules.relocation is not None
    assert rules.relocation.provenance is not None
    location = rules.relocation.provenance.location
    assert location is not None
    assessment = relocation_assessment(
        _trip(relocation=True), rules, 2026, Decimal(60), None
    )

    assert assessment.decision().source == location


@pytest.mark.parametrize("abroad", [False, True])
def test_the_decision_records_the_facts_of_the_transfer(*, abroad: bool) -> None:
    """Three days of 60: 180, half exempt, 90 taxable, the total untouched."""
    rules = _rules_2026()
    event = _trip(
        relocation=True,
        days=3,
        abroad=abroad,
        dependants=0,
        daily_amount=Decimal(60),
    )
    decision = relocation_assessment(event, rules, 2026, Decimal(60), None).decision()

    assert rules.relocation is not None
    assert decision.rule_version == "2026"
    assert decision.amount == Decimal("90.00")
    assert decision.inputs == {
        "days": "3",
        "daily_amount": Decimal(60),
        "dependants": "0",
        "dependent_children": "0",
        "abroad": "true" if abroad else "false",
        "exempt_share": Decimal("0.5"),
        "exempt_left": Decimal("4648.11" if abroad else "1549.37"),
        "exempt_amount": Decimal("90.00"),
    }


def test_a_rule_without_a_source_cites_none() -> None:
    """The decision does not invent where the exempt share comes from."""
    relocation = _rules_2026().relocation
    assert relocation is not None
    rules = relocation.model_copy(update={"provenance": None})
    assessment = RelocationAssessment(_trip(relocation=True), rules, 2026, Decimal(60))

    assert assessment.decision().source is None


def test_a_tax_year_without_the_exemption_names_the_day() -> None:
    """The stop is on the day of the transfer."""
    rules = _rules_2026().model_copy(update={"relocation": None})
    event = _trip(relocation=True)

    with pytest.raises(MissingRuleError) as error:
        relocation_assessment(event, rules, 2026, Decimal(60), None)

    assert error.value.as_of == event.event_date


def test_a_tax_year_without_the_exemption_names_the_capability() -> None:
    """A missing transfer exemption is a travel allowance error."""
    rules = _rules_2026().model_copy(update={"relocation": None})

    with pytest.raises(MissingRuleError) as error:
        relocation_assessment(_trip(relocation=True), rules, 2026, Decimal(60), None)

    assert error.value.feature == "travel_allowance"


def test_a_missing_family_diaria_names_the_day_of_the_transfer() -> None:
    """The missing family rule is reported on the date it was needed."""
    event = _trip(relocation=True, dependants=1)

    with pytest.raises(MissingRuleError) as error:
        family_daily(event, None, Decimal(60))

    assert error.value.as_of == event.event_date


def test_a_missing_family_diaria_names_the_missing_ccnl_rule() -> None:
    """The error explains that the CCNL has no diaria for the family."""
    event = _trip(relocation=True, dependants=1)

    with pytest.raises(MissingRuleError) as error:
        family_daily(event, None, Decimal(60))

    assert error.value.detail == (
        "the CCNL of the run states no diaria of a transfer for the family"
    )


def test_a_missing_family_diaria_explains_how_to_supply_the_amount() -> None:
    """The caller can supply a combined daily amount without listing dependants."""
    event = _trip(relocation=True, dependants=1)

    with pytest.raises(MissingRuleError) as error:
        family_daily(event, None, Decimal(60))

    assert error.value.remediation == (
        "Pass the family's diaria as daily_amount, no dependants."
    )


def test_a_transfer_only_ccnl_asks_for_the_trip_amount() -> None:
    """The domestic hourly contract prices a transfer but not a trasferta."""
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    terms = TravelTerms(present(ccnl.work_rules).travel_allowance, "test")

    with pytest.raises(MissingRuleError) as error:
        relocated(_trip(), terms)

    assert error.value.detail == (
        "the CCNL of the run pays a diaria of transfers alone: state daily_amount"
    )


def test_the_stop_for_the_family_names_the_capability() -> None:
    """The dependants move and no CCNL terms are there."""
    event = _trip(relocation=True, dependants=1)

    with pytest.raises(MissingRuleError) as error:
        family_daily(event, None, Decimal(60))

    assert error.value.feature == "travel_allowance"


@pytest.mark.parametrize(
    ("changes", "hourly"),
    [
        pytest.param({"relocation": True}, True, id="transfer"),
        pytest.param({}, False, id="trasferta"),
        pytest.param({"relocation": True, "dependants": 1}, False, id="family"),
    ],
)
def test_a_missing_fact_of_the_employer_names_the_day_of_the_event(
    changes: dict[str, object], *, hourly: bool
) -> None:
    """A CCNL with a legacy section needs to know whether the employer is one."""
    rules = cast("CcnlTravelAllowance", SimpleNamespace(legacy_section=object()))
    terms = TravelTerms(
        rules,
        "x",
        hourly=cast("HourlyTerms", SimpleNamespace(level_code="1")) if hourly else None,
    )
    event = _trip(**changes)
    ask = (
        partial(family_daily, event, terms, Decimal(60))
        if "dependants" in changes
        else partial(relocated, event, terms)
    )

    with pytest.raises(MissingRuleError) as error:
        ask()

    assert error.value.as_of == event.event_date


def _months_of_half_and_one() -> TravelTerms:
    clause = RelocationMonths(
        family=Decimal(1), alone=Decimal("0.5"), lodged_share=Decimal("0.5")
    )
    rules = SimpleNamespace(relocation_share=None, relocation_months=clause)
    stub = SimpleNamespace(
        resolved=lambda _day: rules,
        hourly=SimpleNamespace(level_code="1"),
        monthly=lambda _base, _excluded: Decimal(1000),
    )
    return cast("TravelTerms", stub)


def test_the_months_of_a_lodged_worker_are_reduced() -> None:
    """Half a month of 1,000 alone, halved again by the lodging: 250."""
    event = _trip(relocation=True, meals_lodging="one")
    moved = relocated(event, _months_of_half_and_one())

    assert moved.daily_amount == Decimal("250.00")


def test_the_months_of_a_family_leave_no_family_to_add() -> None:
    """A whole month with dependants, once."""
    event = _trip(relocation=True, dependants=1, dependent_children=2)
    moved = relocated(event, _months_of_half_and_one())

    assert (moved.daily_amount, moved.dependants, moved.dependent_children) == (
        Decimal("1000.00"),
        0,
        0,
    )
