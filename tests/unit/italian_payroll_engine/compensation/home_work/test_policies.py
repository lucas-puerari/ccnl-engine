"""What the tariffs of the home work pay in a month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.models import CCNL
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.home_work.policies import (
    EXPENSES,
    HOURS_UNKNOWN,
    INCAPACITY,
    INDIRECT,
    PAID_BY_TARIFF,
    PAY_UNKNOWN,
    HomeWorkBasis,
    home_work_basis,
    home_work_tfr,
)
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.proration.services import run_proration
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.provenance.source.models import SourceLocation
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.commission.rules import with_commission

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("comunicazione-artigianato-confartigianato")
_RULES = present(_CCNL.parameters.home_work)
_CHAIN = MonthlyPayChain(base=Decimal(1730), seniority=Decimal(50), allowances=())
_ROLE = frozenset({"lavorante_a_domicilio"})


def _basis(
    pay: str | None, hours: str | None = None, **changed: object
) -> HomeWorkBasis:
    facts = None
    if pay is not None:
        facts = HomeWorkFacts(Decimal(pay), None if hours is None else Decimal(hours))
    return HomeWorkBasis(
        hours=None,
        divisor=Decimal(173),
        rules=_RULES.model_copy(update=changed),
        facts=facts,
        fund_elements=frozenset({"ebna_element"}),
    )


def _paid(basis: HomeWorkBasis, chain: MonthlyPayChain = _CHAIN) -> dict[str, Decimal]:
    found = basis.apply(chain)
    assert found.seniority == 0
    return {"base": found.base} | {a.code: v for a, v in found.allowances}


@pytest.mark.parametrize(
    ("pay", "hours", "base"),
    [
        ("1000", None, "1000.00"),
        ("1000", "0", "1000.00"),
        ("1070", "100", "1070.00"),
        ("1069.99", "100", "1070.00"),
        ("1000", "120", "1284.00"),
        ("0", "10", "107.00"),
    ],
)
def test_the_hours_set_the_least_of_the_tariffs(
    pay: str, hours: str | None, base: str
) -> None:
    """An hour of 1,730 / 173 and 7%: 10.70."""
    assert _paid(_basis(pay, hours))["base"] == Decimal(base)


def test_a_ccnl_without_a_minimum_gain_pays_the_tariffs() -> None:
    """Orafi: the hours are not read, nor asked."""
    basis = _basis("1000", "200", minimum_gain=None)

    assert _paid(basis)["base"] == Decimal("1000.00")
    assert basis.inputs()["minimum_gain"] == "none"
    assert _basis("1000", minimum_gain=None).issue() is None


def test_the_shares_are_on_the_whole_pay() -> None:
    """The element is in the 22% and the 3%; another allowance is of the table."""
    chain = with_commission(_CHAIN, Decimal(30), "ebna_element", "in place of EBNA")
    chain = with_commission(chain, Decimal(99), "other", "of the inside workers")

    assert _paid(_basis("1000"), chain) == {
        "base": Decimal("1000.00"),
        "ebna_element": Decimal(30),
        INDIRECT: Decimal("226.60"),
        EXPENSES: Decimal("30.90"),
    }

    for idle in (_basis(None), _basis("0"), _basis("0", "0")):
        nothing = idle.apply(chain)
        assert nothing.base + nothing.seniority + nothing.allowances_total == 0


def test_incapacity_share_is_separate_and_uses_the_tariff_plus_fund_elements() -> None:
    """Half a percent of EUR 1,030 is EUR 5.15, not EUR 5 or EUR 51.50."""
    chain = with_commission(_CHAIN, Decimal(30), "ebna_element", "fund element")
    found = _paid(_basis("1000", incapacity_share=Decimal("0.005")), chain)
    assert found[INCAPACITY] == Decimal("5.15")
    assert found[INDIRECT] == Decimal("226.60")
    assert found[EXPENSES] == Decimal("30.90")
    assert INCAPACITY not in _paid(_basis("1000"), chain)
    assert INCAPACITY not in _paid(_basis("0", incapacity_share=Decimal("0.005")))


def test_a_ccnl_without_a_refund_pays_none() -> None:
    """Legno Federlegno: the 22% alone."""
    paid = _paid(_basis("1000", expenses_share=None))

    assert paid == {"base": Decimal(1000), INDIRECT: Decimal(220)}


def test_the_next_months_are_expected_to_pay_the_same() -> None:
    """The projection of the year is on the tariffs, not on the table."""
    basis = _basis("1000", "80")

    assert basis.recurring(_CHAIN) == basis.apply(_CHAIN)
    assert HourlyBasis(hours=None, divisor=Decimal(173)).recurring(_CHAIN) is _CHAIN


def test_the_kind_of_the_basis() -> None:
    """No hours worked and no table."""
    basis = _basis("1000")
    table = HourlyBasis(hours=None, divisor=Decimal(173))

    assert (basis.by_hours, basis.by_piece) == (False, True)
    assert (table.by_hours, table.by_piece) == (True, False)


@pytest.mark.parametrize(
    ("pay", "hours", "due", "missing", "reason"),
    [
        (None, None, True, True, PAY_UNKNOWN),
        ("0", None, False, False, PAID_BY_TARIFF),
        ("0", "0", False, False, PAID_BY_TARIFF),
        ("0", "10", True, False, PAID_BY_TARIFF),
        ("1", None, True, False, PAID_BY_TARIFF),
    ],
)
def test_what_a_month_owes(
    pay: str | None, hours: str | None, due: bool, missing: bool, reason: str
) -> None:
    """A month without work owes nothing, one not stated is not that."""
    basis = _basis(pay, hours)

    assert basis.nothing_due is not due
    assert basis.missing is missing
    assert basis.reason == reason


def test_the_inputs_of_the_decision() -> None:
    """Each is said, "none" when it is not known."""
    assert _basis("1000", "80").inputs() == {
        "tariff_pay": Decimal(1000),
        "measured_hours": Decimal(80),
        "hourly_divisor": Decimal(173),
        "minimum_gain": Decimal("0.07"),
    }
    unknown = _basis(None).inputs()
    assert (unknown["tariff_pay"], unknown["measured_hours"]) == ("none", "none")
    assert _basis("1").inputs()["measured_hours"] == "none"


@pytest.mark.parametrize(
    ("pay", "code", "fact", "words"),
    [
        (None, PAY_UNKNOWN, "home_work", "state PeriodFacts.home_work"),
        ("1000", HOURS_UNKNOWN, "measured_hours", "at least 7% more"),
    ],
)
def test_what_is_missing_blocks(
    pay: str | None, code: str, fact: str, words: str
) -> None:
    """The pay always, the hours for the minimum gain."""
    issue = present(_basis(pay).issue())

    assert (issue.code, issue.fact, issue.capability) == (code, fact, "base_salary")
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert words in issue.message


def test_nothing_is_missing() -> None:
    """The hours stated, or no tariff to compare."""
    assert _basis("1000", "80").issue() is None
    assert _basis("0").issue() is None


def _request(**facts: object) -> PeriodCalculationRequest:
    fields: dict[str, Any] = {
        "roles": _ROLE,
        "home_work": None,
        "contract_type": None,
        "weekly_hours": None,
        "full_time_weekly_hours": None,
        "paid_holiday_days": None,
        "individual_elements": (),
        "events": (),
    }
    return cast("PeriodCalculationRequest", SimpleNamespace(**fields | facts))


def test_the_basis_of_a_home_worker() -> None:
    """The clause, the facts, the divisor and the elements of the funds."""
    facts = HomeWorkFacts(Decimal(1000))
    day, operaio = date(2026, 3, 1), WorkerCategory.OPERAIO

    assert home_work_basis(_request(home_work=facts), _CCNL, day, operaio) == (
        HomeWorkBasis(
            hours=None,
            divisor=Decimal(173),
            rules=_RULES,
            facts=facts,
            fund_elements=frozenset({"ebna_element", "sanarti_element"}),
        )
    )
    assert home_work_basis(_request(roles=None), _CCNL, day, operaio) is None
    with pytest.raises(InvalidInputError, match="does not pay as a home") as raised:
        home_work_basis(_request(roles=None, home_work=facts), _CCNL, day, operaio)
    assert raised.value.field == "PeriodFacts.home_work"
    with pytest.raises(InvalidInputError, match=r"WorkerCategory\.OPERAIO"):
        home_work_basis(_request(), _CCNL, day, WorkerCategory.IMPIEGATO)


@pytest.mark.parametrize(
    "name", ["night_hours", "holiday_hours", "night_holiday_hours"]
)
def test_a_home_work_hour_without_a_share_is_rejected(name: str) -> None:
    """A positive hour without a contractual share cannot silently earn zero."""
    facts = HomeWorkFacts(Decimal(1000), **{name: Decimal(2)})
    with pytest.raises(InvalidInputError) as raised:
        home_work_basis(
            _request(home_work=facts),
            _CCNL,
            date(2026, 3, 1),
            WorkerCategory.OPERAIO,
        )
    assert raised.value.field == f"HomeWorkFacts.{name}"


def test_home_work_shares_must_be_less_than_one() -> None:
    """A premium share of 100% is outside the contractual share domain."""
    bad = _CCNL.model_dump(mode="json")
    bad["parameters"]["home_work"]["night_holiday_share"] = "1"
    with pytest.raises(ValidationError, match="night_holiday_share"):
        CCNL.model_validate(bad)


@pytest.mark.parametrize(
    ("basis", "quota"),
    [
        (None, "0"),
        (HourlyBasis(hours=None, divisor=Decimal(173)), "0"),
        (_basis("1000"), "74.03"),
    ],
)
def test_the_tfr_of_the_pay_of_the_tariffs(
    basis: HourlyBasis | None, quota: str
) -> None:
    """7.4% of what the run pays, 1,000.40 here, to the cent."""
    run = SimpleNamespace(
        proration=SimpleNamespace(hourly=basis),
        chain=SimpleNamespace(base=Decimal("1000.40"), allowances=()),
    )

    assert home_work_tfr(cast("RunContext", run)) == Decimal(quota)


def test_the_premium_counts_in_each_share_but_tfr_uses_only_tariff_and_premium() -> (
    None
):
    """Premium (2 x .25 + 3 x .40 + 4 x .60) x 10 = 41; whole pay is 1071."""
    basis = replace(
        _basis(
            "1000",
            night_share=Decimal(".25"),
            holiday_share=Decimal(".40"),
            night_holiday_share=Decimal(".60"),
            incapacity_share=Decimal(".005"),
        ),
        facts=HomeWorkFacts(
            Decimal(1000),
            night_hours=Decimal(2),
            holiday_hours=Decimal(3),
            night_holiday_hours=Decimal(4),
        ),
    )
    chain = with_commission(_CHAIN, Decimal(30), "ebna_element", "fund element")
    paid = basis.apply(chain)
    assert {allowance.code: amount for allowance, amount in paid.allowances} == {
        "ebna_element": Decimal(30),
        "home_work_night_holiday": Decimal(41),
        INDIRECT: Decimal("235.62"),
        INCAPACITY: Decimal("5.36"),
        EXPENSES: Decimal("32.13"),
    }
    (premium,) = (
        allowance
        for allowance, _amount in paid.allowances
        if allowance.code == "home_work_night_holiday"
    )
    assert premium.tfr_relevant is False
    ctx = cast(
        "RunContext",
        SimpleNamespace(proration=SimpleNamespace(hourly=basis), chain=paid),
    )
    # 7.4% of 1,041, not of 1,071 or of the indirect amounts.
    assert home_work_tfr(ctx) == Decimal("77.03")


def test_the_clause_has_a_place_in_the_text() -> None:
    """The decision names it."""
    location = _RULES.provenance.location

    assert isinstance(location, SourceLocation)
    assert location.page == "49"


def test_the_run_cites_the_clause() -> None:
    """The page of art. 54 is the source of the pay, the rule comes first."""
    request = _request(
        home_work=HomeWorkFacts(Decimal(1000)),
        service_percentage_pay=None,
        ordinary_hours_worked=None,
        employment_period=None,
        work_pattern=None,
        opening_state=PeriodState.zero(),
        period_id=PeriodId(2026, 3),
        level_code="4",
        weekly_rest_day=Weekday.SUNDAY,
    )
    paid = run_proration(request, _CCNL, RunKind.REGULAR, WorkerCategory.OPERAIO)

    assert isinstance(paid.hourly, HomeWorkBasis)
    assert paid.source == _RULES.provenance.location
    assert paid.rules[0][0].endswith(f"{_CCNL.meta.ccnl_id}:home_work")
    assert paid.rules[0][1] == _RULES.provenance
    assert run_proration(request, _CCNL, RunKind.THIRTEENTH).hourly is None


def test_measured_minutes_are_paid_on_top_of_the_tariffs() -> None:
    """An hour of 1,038 / 173 is 6.00, a minute 0.10, with 4% of piecework 0.104.

    An ancillary of 4.80 a day adds 0.01 a minute: 50 + 1,000 x 0.114 = 164.00.
    """
    facts = HomeWorkFacts(
        Decimal(50),
        tariff_minutes=Decimal(1000),
        piecework_share=Decimal("0.04"),
        daily_ancillary=Decimal("4.80"),
    )
    basis = replace(_basis("0"), facts=facts)
    chain = MonthlyPayChain(base=Decimal(1038), seniority=Decimal(0), allowances=())

    assert _paid(basis, chain)["base"] == Decimal("164.00")
