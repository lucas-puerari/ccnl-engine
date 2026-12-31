"""The agreed diaria: the days not travelled and the share that is pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.agreed.rules import (
    AGREED_DIARIA,
    agreed_clause,
    at_level,
    clause_of,
    monthly_pay_share,
    paid_share,
    with_diaria_pay,
)
from italian_payroll_engine.variable_pay.travel.rules import tfr_part
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms

pytestmark = pytest.mark.census("commercio-confcommercio")

_CCNL = load_ccnl("commercio-confcommercio")
_CLAUSE = clause_of(_CCNL, "OV1", frozenset())
_OV1 = ("commercio-confcommercio", "OV1")
_FEATURE = "travel_allowance"


def _idle(**changes: object) -> TravelAllowanceEvent:
    return _trip(**{
        "outside_municipality": False,
        "overnight": None,
        "daily_amount": Decimal(60),
        "tfr_base": None,
        "not_travelled": True,
        **changes,
    })


def _terms(
    level: str = "OV1",
    *,
    hourly: bool = True,
    resolved: bool = True,
    ccnl_tfr: str | None = "above_exempt",
    role: str | None = None,
    held: frozenset[str] | None = None,
) -> TravelTerms:
    clause = present(_CLAUSE).model_copy(update={"role": role}) if role else _CLAUSE
    rules = SimpleNamespace(agreed_diaria=clause, tfr_base=ccnl_tfr)
    return cast(
        "TravelTerms",
        SimpleNamespace(
            resolved=lambda _day: rules if resolved else None,
            hourly=SimpleNamespace(level_code=level) if hourly else None,
            roles=held,
        ),
    )


def _with_work(ccnl: CCNL, **changes: object) -> CCNL:
    work = ccnl.work_rules
    assert work is not None
    changed = work.model_copy(update=changes)
    return ccnl.model_copy(update={"work_rules": changed})


def test_the_clause_is_the_levels_own() -> None:
    """OV1 and OV2 have it; level 4, no rules and no trasferta do not."""
    assert _CLAUSE is not None
    assert _CLAUSE.pay_share == Decimal("0.5")
    assert _CLAUSE.not_travelled_share == Decimal("0.4")
    assert clause_of(_CCNL, "OV2", frozenset()) is _CLAUSE
    assert clause_of(_CCNL, "4", frozenset()) is None
    assert (
        clause_of(_CCNL.model_copy(update={"work_rules": None}), "OV1", frozenset())
        is None
    )
    assert (
        clause_of(_with_work(_CCNL, travel_allowance=None), "OV1", frozenset()) is None
    )
    assert at_level(None, "OV1", frozenset()) is None
    assert at_level(_CLAUSE, None, frozenset()) is None


def test_the_clause_of_an_event_needs_the_terms() -> None:
    """No terms, no resolved rules, no level or another level: none."""
    assert agreed_clause(_trip(), _terms()) is _CLAUSE
    assert agreed_clause(_trip(), None) is None
    assert agreed_clause(_trip(), _terms(resolved=False)) is None
    assert agreed_clause(_trip(), _terms(hourly=False)) is None
    assert agreed_clause(_trip(), _terms("4")) is None


def test_a_day_is_paid_whole_or_two_fifths() -> None:
    """1 for a day travelled, 0.4 for one that is not."""
    assert paid_share(_trip(), None) == Decimal(1)
    assert paid_share(_idle(), _terms()) == Decimal("0.4")


def test_another_level_is_paid_no_day_not_travelled() -> None:
    """Level 4 has no clause: a missing rule, naming the day."""
    event = _idle()
    with pytest.raises(MissingRuleError) as raised:
        paid_share(event, _terms("4"))
    assert str(raised.value).endswith(
        ": the CCNL pays no diaria for the days not travelled of the worker"
    )
    assert raised.value.as_of == event.event_date
    assert raised.value.feature == _FEATURE


@pytest.mark.parametrize(
    ("event", "terms", "part"),
    [
        (_trip(tfr_base=None), _terms(), ("agreed_share", "61.73")),
        (_trip(tfr_base="none"), _terms(), ("none", "0")),
        (_trip(tfr_base="whole"), _terms(), ("whole", "123.45")),
        (_trip(tfr_base="above_exempt"), _terms(), ("above_exempt", "30")),
        (_trip(tfr_base=None), _terms("4"), ("above_exempt", "30")),
        (
            _trip(tfr_base=None, relocation=True),
            _terms(ccnl_tfr="none"),
            ("none", "0"),
        ),
    ],
    ids=["half", "none", "whole", "above", "other-level", "transfer"],
)
def test_what_enters_the_tfr_base(
    event: TravelAllowanceEvent, terms: TravelTerms, part: tuple[str, str]
) -> None:
    """Of 123.45 paid and 30 taxable: half is 61.725, 61.73 rounded half up."""
    base, amount = tfr_part(event, terms, Decimal("123.45"), Decimal(30))

    assert (base, amount) == (part[0], Decimal(part[1]))


@pytest.mark.parametrize(
    ("taxable", "part"),
    [
        ("61.72", ("agreed_share", "61.73")),
        ("61.73", ("above_exempt", "61.73")),
        ("90.00", ("above_exempt", "90.00")),
    ],
)
def test_the_larger_part_enters_the_tfr_base(
    taxable: str, part: tuple[str, str]
) -> None:
    """Half of 123.45, or the taxable part once it is no smaller."""
    event = _trip(tfr_base=None)

    assert tfr_part(event, _terms(), Decimal("123.45"), Decimal(taxable)) == (
        part[0],
        Decimal(part[1]),
    )


@pytest.mark.parametrize("terms", [None, _terms("4", ccnl_tfr=None)])
def test_no_tfr_rule_is_a_missing_rule(terms: TravelTerms | None) -> None:
    """Neither the event nor the CCNL: the run does not guess."""
    with pytest.raises(MissingRuleError, match="states no TFR rule"):
        tfr_part(_trip(tfr_base=None), terms, Decimal(1), Decimal(1))


def test_the_average_gives_half_a_month() -> None:
    """1,000.01 gives 500.005, unrounded; none stated gives zero."""
    assert monthly_pay_share(_CCNL, "OV1", frozenset(), Decimal("1000.01")) == Decimal(
        "500.005"
    )
    assert monthly_pay_share(_CCNL, "OV1", frozenset(), None) == Decimal(0)
    assert monthly_pay_share(_CCNL, "4", frozenset(), None) == Decimal(0)


def test_an_average_for_another_level_is_rejected() -> None:
    """Level 4 has no agreed diaria: the average is an error, zero too."""
    with pytest.raises(InvalidInputError) as raised:
        monthly_pay_share(_CCNL, "4", frozenset(), Decimal(0))
    assert raised.value.field == "PeriodFacts.agreed_diaria_average"
    assert raised.value.feature == _FEATURE
    assert str(raised.value).startswith(
        "level 4 of commercio-confcommercio has no agreed diaria that is part of "
        "the pay"
    )


def test_the_chain_takes_the_share_as_an_allowance() -> None:
    """A last allowance outside part time and apprenticeship; zero adds none."""
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())

    assert with_diaria_pay(chain, Decimal(0)) is chain
    ((allowance, amount),) = with_diaria_pay(chain, Decimal(500)).allowances
    assert amount == Decimal(500)
    assert allowance.code == AGREED_DIARIA == "agreed_diaria"
    assert allowance.description == "pay share of the diaria fissa (istituti riflessi)"
    assert allowance.part_time_proportionable is False
    assert allowance.apprenticeship_pct_relevant is False
    (period,) = allowance.monthly.periods
    assert (period.valid_from, period.valid_until) == (date.min, None)
    assert period.value == Decimal(500)


def _travel(result: PeriodResult) -> dict[str, object]:
    (decision,) = (d for d in result.decisions if d.reason_code == "not_travelled")
    return {**decision.inputs, "taxable": decision.amount}


def test_the_days_not_travelled_are_taxed_in_full() -> None:
    """40 days at 12.34 x 2/5 = 4.936: 197.44, rounded on the total."""
    inputs = _travel(_run(_idle(days=40, daily_amount=Decimal("12.34")), ccnl=_OV1))

    assert inputs["taxable"] == Decimal("197.44")
    assert inputs["exempt_amount"] == Decimal(0)
    assert inputs["tfr_base"] == "above_exempt"


@pytest.mark.parametrize("not_travelled", [True, False])
def test_the_most_days_of_an_event(*, not_travelled: bool) -> None:
    """A year of days not travelled, a month of trasferta."""
    most = 366 if not_travelled else 31
    assert _idle(days=most, not_travelled=not_travelled).days == most
    with pytest.raises(InvalidInputError) as raised:
        _idle(days=most + 1, not_travelled=not_travelled)
    assert raised.value.field == "TravelAllowanceEvent.days"


@pytest.mark.parametrize("flag", ["outside_municipality", "relocation"])
def test_a_day_not_travelled_is_no_trip(flag: str) -> None:
    """Outside the comune or in a transfer the worker does travel."""
    with pytest.raises(InvalidInputError) as raised:
        _idle(**{flag: True})
    assert raised.value.field == "TravelAllowanceEvent.not_travelled"
    assert raised.value.feature == _FEATURE
    assert str(raised.value).startswith(
        "days not travelled are neither outside the comune nor of a transfer"
    )


def test_the_flag_is_a_boolean() -> None:
    """A text is refused, naming the field."""
    with pytest.raises(InvalidInputError) as raised:
        _idle(not_travelled="yes")
    assert raised.value.field == "TravelAllowanceEvent.not_travelled"
