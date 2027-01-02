"""The diaria of a transfer: the family's diarie and art. 51 c. 7 TUIR.

Commercio level 4, March 2026: the art. 183 diaria with a night away is
137.05.  Art. 186 b) 4 pays it for the worker and each dependant, three
fifths (82.23) for each dependent child.  Art. 51 c. 7 TUIR leaves half of
a transfer allowance out of the income, up to 1,549.37 a year in Italy and
4,648.11 abroad.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import (
    InvalidInputError,
    MissingRequiredFactError,
    MissingRuleError,
)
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
from tests.unit.italian_payroll_engine.variable_pay.travel.test_daily_share import _trip

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.models import TravelAllowanceRules
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance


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
    assert error.value.feature == "travel_allowance"
    assert error.value.as_of == event.event_date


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


@pytest.mark.parametrize(
    ("used", "reason", "taxable"),
    [
        ("1489.37", "relocation_within_cap", "60.00"),
        ("1489.38", "relocation_above_cap", "60.01"),
    ],
)
def test_a_transfer_is_within_the_cap_up_to_the_last_cent(
    used: str, reason: str, taxable: str
) -> None:
    """Half of 2 x 60 is 60: 60.00 left hold it, 59.99 do not."""
    event = _trip(relocation=True, relocation_exempt_used=Decimal(used))
    decision = relocation_assessment(
        event, _rules_2026(), 2026, Decimal(60), None
    ).decision()

    assert (decision.reason_code, decision.amount) == (reason, Decimal(taxable))
    assert decision.status is CalculationStatus.FINAL


def test_every_member_of_the_family_adds_a_diaria() -> None:
    """Commercio art. 186: 60 + 2 x 60 + 2 x 36 are 252.00 a day."""
    ccnl = load_ccnl("commercio-confcommercio")
    terms = TravelTerms(present(ccnl.work_rules).travel_allowance, "test")
    event = _trip(relocation=True, dependants=2, dependent_children=2)

    assessment = relocation_assessment(event, _rules_2026(), 2026, Decimal(60), terms)

    assert assessment.daily == Decimal("252.00")


def test_the_elements_left_out_are_not_in_the_months() -> None:
    """Half of 1,000 without the 200 of an element the clause leaves out."""
    clause = RelocationMonths(
        family=Decimal(1), alone=Decimal("0.5"), excluded=("EDR",)
    )
    pay = (("BASE", Decimal(800)), ("EDR", Decimal(200)))
    terms = TravelTerms(None, "x", monthly_pay=Decimal(1000), pay_parts=pay)

    paid = _months_paid(_trip(relocation=True), clause, terms)

    assert paid.daily_amount == Decimal("400.00")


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


def test_a_missing_family_diaria_stops_with_its_context() -> None:
    """No diaria for the family: the day, the capability and what to pass."""
    event = _trip(relocation=True, dependants=1)

    with pytest.raises(MissingRuleError) as error:
        family_daily(event, None, Decimal(60))

    assert error.value.detail == (
        "the CCNL of the run states no diaria of a transfer for the family"
    )
    assert error.value.as_of == event.event_date
    assert error.value.feature == "travel_allowance"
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
        resolved=lambda _day, **_: rules,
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


def _from_2026(amount: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(amount)
            ),
        )
    )


def _by_distance(**facts: object) -> Decimal | None:
    """Pay months of 1,000 and days of 35.00, more of both for a further transfer.

    Returns:
        The amount of the transfer.
    """
    diaria = _from_2026("35.00")
    further = RelocationMonths(
        alone=Decimal(4),
        family=Decimal(8),
        diaria=diaria,
        days_alone=90,
        days_family=120,
    )
    clause = RelocationMonths(
        alone=Decimal(1),
        family=Decimal(1),
        by_scope={
            "further": further,
            "province": RelocationMonths(alone=Decimal(1), family=Decimal(2)),
        },
    )
    terms = TravelTerms(None, "x", monthly_pay=Decimal(1000))
    return _months_paid(_trip(relocation=True, **facts), clause, terms).daily_amount


@pytest.mark.parametrize(
    ("facts", "amount"),
    [
        ({"relocation_scope": "further"}, "7150.00"),
        ({"relocation_scope": "further", "dependants": 1}, "12200.00"),
        ({"relocation_scope": "province", "dependent_children": 1}, "2000.00"),
    ],
    ids=["alone", "family", "no-diaria"],
)
def test_a_transfer_is_paid_by_its_distance(
    facts: dict[str, object], amount: str
) -> None:
    """Mobilità art. 78: 4 x 1,000 + 90 x 35.00; 8 x 1,000 + 120 x 35.00."""
    assert _by_distance(**facts) == Decimal(amount)


def test_a_transfer_needs_the_distance_the_clause_reads() -> None:
    """The error names the field."""
    with pytest.raises(MissingRequiredFactError) as error:
        _by_distance()

    assert str(error.value) == (
        "the CCNL pays a transfer by its distance, which the event leaves out"
    )
    assert error.value.feature == "travel_allowance"
    assert error.value.remediation == "State TravelAllowanceEvent.relocation_scope."


def test_the_days_of_a_transfer_before_their_amount() -> None:
    """A day out of the series is a missing rule of the CCNL."""
    with pytest.raises(MissingRuleError) as error:
        _by_distance(relocation_scope="further", event_date=date(2025, 12, 31))

    assert (error.value.ruleset, error.value.feature) == ("x", "travel_allowance")
