"""The least piecework profit on rules of other shapes, and what is refused."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import PieceworkEvent
from italian_payroll_engine.variable_pay.piecework.models import (
    PieceworkGuarantee,
    PieceworkRules,
)
from italian_payroll_engine.variable_pay.piecework.rules import (
    piecework_floor,
    piecework_in_premiums,
    piecework_monthly_base,
    piecework_rules,
)
from italian_payroll_engine.working_time.hourly.policies import PIECEWORK, HourlyTerms

_DAY = date(2026, 9, 30)
_EVENT = PieceworkEvent(_DAY, Decimal(100), Decimal(0))
_SETTLING = PieceworkEvent(
    _DAY, Decimal(100), Decimal(0), "settling", average_profit=Decimal(2)
)
_CHAIN = MonthlyPayChain(base=Decimal(1730), seniority=Decimal(50), allowances=())


def _terms(
    ccnl_id: str = "metalmeccanico-federmeccanica", *, apprentice: bool = False
) -> HourlyTerms:
    return HourlyTerms(
        ccnl=load_ccnl(ccnl_id),
        chain=_CHAIN,
        level_code="C3",
        apprentice=apprentice,
        ruleset=ccnl_id,
    )


def _series(share: str, start: date = date(2020, 1, 1)) -> TimeSeries:
    period = ValidityPeriod(valid_from=start, valid_until=None, value=Decimal(share))
    return TimeSeries(periods=(period,))


def _rules(**changes: object) -> PieceworkRules:
    work = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert work is not None
    assert work.piecework is not None
    return PieceworkRules.model_validate({
        "provenance": work.piecework.provenance,
        **changes,
    })


def test_one_share_for_every_level() -> None:
    """Gomma plastica, 8% at every level: 1,730 / 173 x 8% x 100 = 80.00.

    The seniority is not in the paga base.
    """
    floor = piecework_floor(_EVENT, _rules(minimum=_series("0.08")), _terms())

    assert floor.amount == Decimal("80.00")
    assert floor.share == Decimal("0.08")
    assert floor.hourly_minimum == Decimal(10)
    assert floor.guaranteed is None


def test_only_named_allowances_enter_the_floor_base() -> None:
    """The base is 1,730 + 173 IPO - 10 deduction, not including EDR or seniority."""
    rules = _rules(
        minimum=_series("0.04"), base_allowances={"IPO"}, base_deduction={"C3": 10}
    )
    chain = replace(
        _CHAIN,
        allowances=(
            (
                Allowance(code="IPO", description="Position", monthly=_series("173")),
                Decimal(173),
            ),
            (
                Allowance(code="EDR", description="Fixed", monthly=_series("10.33")),
                Decimal("10.33"),
            ),
        ),
    )
    assert piecework_monthly_base(rules, chain, "C3") == Decimal(1893)
    assert piecework_monthly_base(rules, _CHAIN, "C3") == Decimal(1720)


def test_a_guarantee_need_not_invent_a_national_minimum() -> None:
    """There is no minimum; the settling guarantee still pays 80% of 2 times 100."""
    rules = _rules(guarantees={"settling": PieceworkGuarantee(share=Decimal("0.8"))})
    assert piecework_floor(_EVENT, rules, _terms()).share is None
    assert piecework_floor(_SETTLING, rules, _terms()).amount == Decimal(160)


def test_a_level_outside_the_table_has_no_minimum() -> None:
    """The table names a B1 alone: nothing is guaranteed to a C3."""
    rules = _rules(minimum_by_level={"B1": _series("0.0096")})
    floor = piecework_floor(_EVENT, rules, _terms())

    assert (floor.share, floor.amount) == (None, Decimal("0.00"))


@pytest.mark.parametrize(
    ("with_minimum", "amount"), [(True, "400.00"), (False, "160.00")]
)
def test_a_guaranteed_share_with_and_without_the_minimum(
    *, with_minimum: bool, amount: str
) -> None:
    """80% of 2.00 for 100 hours is 160.00; the minimum of 40% is 400.00."""
    rules = _rules(
        minimum=_series("0.40"),
        guarantees={
            "settling": PieceworkGuarantee(
                share=Decimal("0.8"), with_minimum=with_minimum
            )
        },
    )

    assert piecework_floor(_SETTLING, rules, _terms()).amount == Decimal(amount)


def test_a_kind_of_hours_the_ccnl_does_not_name_is_refused() -> None:
    """Without a share for the settling tariffs the run stops."""
    rules = _rules(minimum=_series("0.08"))

    with pytest.raises(MissingRuleError, match="settling") as error:
        piecework_floor(_SETTLING, rules, _terms())
    assert error.value.feature == "piecework"


def test_a_day_before_the_table_is_refused() -> None:
    """A share from 1 October 2026 says nothing of September."""
    rules = _rules(minimum=_series("0.08", date(2026, 10, 1)))

    with pytest.raises(MissingRuleError) as error:
        piecework_floor(_EVENT, rules, _terms())
    assert error.value.ruleset == "metalmeccanico-federmeccanica"


def test_a_run_without_a_minimo_is_refused() -> None:
    """There is nothing to measure the share on."""
    with pytest.raises(MissingRuleError, match="minimo"):
        piecework_floor(_EVENT, _rules(minimum=_series("0.08")), HourlyTerms())


def test_a_ccnl_without_the_rule_is_refused() -> None:
    """Commercio has no piecework: the profit is stated in another way."""
    with pytest.raises(MissingRuleError, match="commercio-confcommercio") as error:
        piecework_rules(_EVENT, _terms("commercio-confcommercio"))
    assert "BonusEvent" in (error.value.remediation or "")


def test_the_apprentice_of_a_ccnl_that_forbids_it() -> None:
    """Federmeccanica does not let an apprentice be paid by piecework."""
    assert not piecework_rules(_EVENT, _terms()).apprentices
    with pytest.raises(InvalidInputError, match="apprentice"):
        piecework_rules(_EVENT, _terms(apprentice=True))


@pytest.mark.parametrize(
    "changes",
    [{}, {"minimum": _series("0.08"), "minimum_by_level": {"C3": _series("0.01")}}],
)
def test_the_minimum_is_one_or_by_level(changes: dict[str, object]) -> None:
    """Neither of the two, or both, is not a rule."""
    with pytest.raises(ValidationError, match="by level"):
        _rules(**changes)


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"hours": Decimal(0)}, "hours"),
        ({"hours": Decimal(745)}, "hours"),
        ({"profit": Decimal(-1)}, "profit"),
        ({"guarantee": "other", "average_profit": Decimal(1)}, "guarantee"),
        ({"guarantee": "settling"}, "average_profit"),
        ({"average_profit": Decimal(1)}, "average_profit"),
        ({"guarantee": "settling", "average_profit": Decimal(-1)}, "average_profit"),
    ],
)
def test_the_event_refuses_a_wrong_field(
    changes: dict[str, object], field: str
) -> None:
    """Each field has its bounds; the average goes with its kind."""
    values = {"event_date": _DAY, "hours": Decimal(1), "profit": Decimal(0), **changes}
    with pytest.raises(InvalidInputError) as error:
        PieceworkEvent(**values)  # type: ignore[arg-type]
    assert error.value.field == f"PieceworkEvent.{field}"


def test_the_shift_break_is_a_distinct_guarantee_kind() -> None:
    """The break kind is accepted while a misspelt break must be rejected."""
    event = PieceworkEvent(
        _DAY, Decimal(2), Decimal(0), "shift_break", average_profit=Decimal("1.50")
    )
    assert event.guarantee == "shift_break"
    with pytest.raises(InvalidInputError, match="guarantee"):
        PieceworkEvent(
            _DAY,
            Decimal(2),
            Decimal(0),
            "shift_breaks",  # type: ignore[arg-type]
            average_profit=Decimal("1.50"),
        )


def _role_terms(level: str = "C3", role: str = "cottimista") -> HourlyTerms:
    return replace(_terms(), level_code=level, roles=frozenset({role}))


def test_the_minimum_enters_the_base_of_a_premium_alone() -> None:
    """1,730 x 0.97% = 16.781 a month in the premium, not in the hour."""
    terms = _role_terms()
    hour = terms.base(_DAY, "f", "overtime")
    premium = terms.base(_DAY, "f", "overtime", supplement=True)

    assert piecework_in_premiums(terms, _DAY) == Decimal("16.7810")
    assert premium.monthly - hour.monthly == Decimal("16.7810")
    assert premium.without({PIECEWORK}).monthly == hour.monthly


def test_no_minimum_in_the_premiums_of_the_others() -> None:
    """Without the role, the chain, the clause or a share for the level."""
    held = _role_terms()

    assert piecework_in_premiums(_terms(), _DAY) == 0
    assert piecework_in_premiums(_role_terms(role="altro"), _DAY) == 0
    assert piecework_in_premiums(_role_terms("B2"), _DAY) == 0
    assert piecework_in_premiums(replace(held, chain=None), _DAY) == 0
    other = load_ccnl("commercio-confcommercio")
    assert piecework_in_premiums(replace(held, ccnl=other), _DAY) == 0
    assert piecework_in_premiums(HourlyTerms(), _DAY) == 0


@pytest.mark.parametrize(
    ("level", "roles", "share"),
    [
        pytest.param("C3", None, "0.01", id="roles-not-stated"),
        pytest.param("C3", frozenset({"other"}), "0.01", id="another-role"),
        pytest.param("C3", frozenset({"gold", "other"}), "0.02", id="the-role"),
        pytest.param("C3", frozenset({"gold", "silver"}), "0.02", id="two-roles"),
        pytest.param("B1", frozenset({"gold"}), None, id="outside-its-table"),
        pytest.param(None, frozenset({"gold"}), None, id="no-level"),
    ],
)
def test_the_table_of_a_role(
    level: str | None, roles: frozenset[str] | None, share: str | None
) -> None:
    """The table of the role stands in place of the general one, whole."""
    rules = _rules(
        minimum_by_level={"C3": _series("0.01"), "B1": _series("0.03")},
        minimum_by_role={
            "silver": {"C3": _series("0.05")},
            "gold": {"C3": _series("0.02")},
        },
    )
    found = rules.minimum_of(level, roles)

    assert (None if found is None else str(found.value_at(_DAY))) == share


def test_the_role_reaches_the_floor_and_the_premiums() -> None:
    """1,730 x 2% = 34.60 a month and 0.20 an hour, the role stated."""
    work = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert work is not None
    rules = _rules(
        minimum_by_level={"C3": _series("0.01")},
        minimum_by_role={"gold": {"C3": _series("0.02")}},
        premium_role="cottimista",
    )
    ccnl = load_ccnl("metalmeccanico-federmeccanica").model_copy(
        update={"work_rules": work.model_copy(update={"piecework": rules})}
    )
    terms = replace(_terms(), ccnl=ccnl, roles=frozenset({"gold", "cottimista"}))

    assert piecework_floor(_EVENT, rules, terms).amount == Decimal("20.00")
    assert piecework_in_premiums(terms, _DAY) == Decimal("34.60")


@pytest.mark.parametrize(
    ("deduction", "base"),
    [
        pytest.param({}, "1730", id="none"),
        pytest.param({"C3": Decimal(730)}, "1000", id="of-the-level"),
        pytest.param({"B1": Decimal(730)}, "1730", id="of-another-level"),
        pytest.param({"C3": Decimal(1731)}, "0", id="over-the-minimo"),
    ],
)
def test_what_the_ccnl_takes_off_the_minimo(
    deduction: dict[str, Decimal], base: str
) -> None:
    """Off the monthly minimo, before the hour and the share."""
    rules = _rules(
        minimum_by_level={"C3": _series("0.05")},
        base_deduction=deduction,
        premium_role="cottimista",
    )
    work = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert work is not None
    ccnl = load_ccnl("metalmeccanico-federmeccanica").model_copy(
        update={"work_rules": work.model_copy(update={"piecework": rules})}
    )
    terms = replace(_role_terms(), ccnl=ccnl)
    floor = piecework_floor(_EVENT, rules, terms)

    assert floor.hourly_minimum == Decimal(base) / 173
    assert piecework_in_premiums(terms, _DAY) == Decimal(base) * Decimal("0.05")
    assert rules.base_of(Decimal(10), None) == Decimal(10)


def test_a_refused_event_names_the_capability_and_its_day() -> None:
    """Without a piecework clause the error says which feature and which day."""
    with pytest.raises(MissingRuleError) as error:
        piecework_rules(_EVENT, HourlyTerms())

    assert (error.value.feature, error.value.as_of) == ("piecework", _DAY)


def test_an_apprentice_who_may_not_is_refused_on_the_event() -> None:
    """The refusal names the event and the capability."""
    with pytest.raises(InvalidInputError) as error:
        piecework_rules(_EVENT, _terms(apprentice=True))

    assert (error.value.field, error.value.feature) == ("PieceworkEvent", "piecework")


def test_a_profit_stated_as_an_element_is_refused_as_an_event() -> None:
    """Edilizia counts the profit in the percentages of the hours."""
    with pytest.raises(InvalidInputError, match="IndividualElement") as error:
        piecework_rules(_EVENT, _terms("edilizia-ance"))

    assert (error.value.field, error.value.feature) == ("PieceworkEvent", "piecework")


def test_a_missing_share_or_chain_names_the_capability_and_day() -> None:
    """Both stops of the floor are about piecework on the day of the event."""
    rules = _rules(minimum=_series("0.08"))
    for event, terms in ((_EVENT, HourlyTerms()), (_SETTLING, _terms())):
        with pytest.raises(MissingRuleError) as error:
            piecework_floor(event, rules, terms)
        assert (error.value.feature, error.value.as_of) == ("piecework", _DAY)


def test_a_table_not_yet_in_force_names_the_capability() -> None:
    """A share from October says nothing of September, floor and premium alike."""
    rules = _rules(
        minimum=_series("0.08", date(2026, 10, 1)), premium_role="cottimista"
    )
    with pytest.raises(MissingRuleError) as floor:
        piecework_floor(_EVENT, rules, _terms())
    work = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert work is not None
    ccnl = load_ccnl("metalmeccanico-federmeccanica").model_copy(
        update={"work_rules": work.model_copy(update={"piecework": rules})}
    )
    with pytest.raises(MissingRuleError) as premium:
        piecework_in_premiums(replace(_role_terms(), ccnl=ccnl), _DAY)

    assert floor.value.feature == "piecework"
    assert premium.value.feature == "piecework"
