"""The daily injury treatment of the edilizia operai paid by the hour.

Art. 28 CNA, Art. 67 ANCPL, Art. 27 ANCE and ANIEM: each calendar day INAIL
indemnifies, Sundays included, the hourly base (minimo, indennità
territoriale di settore, contingenza) times 0.2538 to day 90 and 0.0574 from
day 91, on the weekly hours over seven.  CNA, ANCE and ANIEM from day 1
after the injury, ANCPL from day 4.

A chain of 1,730 over 173 hours is 10 an hour; 40 hours over 7 days are
5.714286 hours a day: 57.142857 a day of base, 14.502857 at 0.2538 and
3.28 at 0.0574.  Injury on 1 January 2026.  These hourly operai
coefficients do not get the 14 / 12 factor for the 13th and 14th months;
a monthly paid impiegato does.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.injury.hourly.rules import (
    HourlyInjuryBand,
    HourlyInjuryIntegration,
    with_hourly_injury,
)
from italian_payroll_engine.absence.insured.models import InjuryRules
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.period.services import bundled_repository

_CNA = "edilizia-artigianato-cna"

_SPEC = HourlyInjuryIntegration(
    standard_weekly_hours=Decimal(40),
    week_days=7,
    bands=(
        HourlyInjuryBand(day_from=1, day_until=91, coefficient=Decimal("0.2538")),
        HourlyInjuryBand(day_from=91, coefficient=Decimal("0.0574")),
    ),
)
_CHAIN = MonthlyPayChain(base=Decimal(1730), seniority=Decimal(0), allowances=())
_INJURY = date(2026, 1, 1)
_FIRST = date(2026, 1, 2)


def _hourly_allowance(code: str, before: str, after: str) -> Allowance:
    """Build an hourly allowance that changes rate after the injury day.

    Returns:
        The allowance, with no monthly amount.
    """
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=_INJURY, valid_until=None, value=Decimal(0)),
            ),
        ),
        hourly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=_INJURY, valid_until=_FIRST, value=Decimal(before)
                ),
                ValidityPeriod(
                    valid_from=_FIRST, valid_until=None, value=Decimal(after)
                ),
            ),
        ),
    )


_HOURLY_CHAIN = replace(
    _CHAIN,
    allowances=(
        (_hourly_allowance("its", "1", "2"), Decimal(0)),
        (_hourly_allowance("evr", "4", "5"), Decimal(0)),
    ),
)
_HOURLY_SPEC = _SPEC.model_copy(update={"base_allowances": ("its",)})


def test_bands_hold_their_days() -> None:
    """Day 0 is the injury day; 90 is the last day of the first band."""
    assert [_SPEC.coefficient(d) for d in (0, 1, 90, 91, 400)] == [
        Decimal(0),
        Decimal("0.2538"),
        Decimal("0.2538"),
        Decimal("0.0574"),
        Decimal("0.0574"),
    ]


@pytest.mark.parametrize(
    ("first", "last", "hours", "expected"),
    [
        (date(2026, 1, 2), date(2026, 1, 31), None, "435.09"),
        (date(2026, 1, 2), date(2026, 1, 2), None, "14.50"),
        (date(2026, 1, 2), date(2026, 1, 2), Decimal(20), "7.25"),
        (date(2026, 4, 2), date(2026, 4, 3), None, "6.56"),
        (date(2026, 4, 1), date(2026, 4, 2), None, "17.78"),
    ],
    ids=["thirty_days", "one_day", "part_time", "past_day_90", "across_day_90"],
)
def test_pay_is_the_coefficients_of_the_days(
    first: date, last: date, hours: Decimal | None, expected: str
) -> None:
    """Thirty days: 14.502857 x 30 = 435.09; 20 hours a week, half a day.

    1 April is day 90 of an injury of 1 January, 2 April day 91: 2 and 3
    April 3.28 x 2 = 6.56; 1 and 2 April 14.502857 + 3.28 = 17.78.
    """
    amount = _SPEC.pay(_CHAIN, Decimal(173), hours, _INJURY, first, last)

    assert amount == Decimal(expected)


def test_named_allowances_join_the_base() -> None:
    """The contingenza of 173 adds 1 an hour: 11 x 5.714286 x 0.2538 = 15.95."""
    level = load_ccnl(_CNA).level_by_code("3")
    allowances = tuple((a, Decimal(173)) for a in level.fixed_allowances)
    chain = MonthlyPayChain(
        base=Decimal(1730), seniority=Decimal(0), allowances=allowances
    )
    spec = _SPEC.model_copy(update={"base_allowances": ("CONTINGENZA",)})
    day = date(2026, 1, 2)

    assert spec.pay(chain, Decimal(173), None, _INJURY, day, day) == Decimal("15.95")
    assert _SPEC.pay(chain, Decimal(173), None, _INJURY, day, day) == Decimal("14.50")


def test_only_named_hourly_allowances_join_the_base_at_the_first_day_rate() -> None:
    """The ITS adds 2, the EVR adds nothing: (10 + 2) x (40/7) x 0.2538 = 17.40."""
    paid = _HOURLY_SPEC.pay(_HOURLY_CHAIN, Decimal(173), None, _INJURY, _FIRST, _FIRST)

    assert paid == Decimal("17.40")


def test_bands_out_of_order_or_empty_are_rejected() -> None:
    """Bands in day order, at least one, each ending after it starts."""
    band = HourlyInjuryBand(day_from=4, coefficient=Decimal("0.2538"))
    with pytest.raises(ValidationError, match="day order"):
        HourlyInjuryIntegration(
            standard_weekly_hours=Decimal(40), week_days=7, bands=(band, band)
        )
    with pytest.raises(ValidationError, match="day order"):
        HourlyInjuryIntegration(
            standard_weekly_hours=Decimal(40), week_days=7, bands=()
        )
    with pytest.raises(ValidationError, match="ends after it starts"):
        HourlyInjuryBand(day_from=4, day_until=4, coefficient=Decimal("0.1"))
    assert HourlyInjuryBand(day_from=4, day_until=5, coefficient=Decimal("0.1"))


@pytest.mark.parametrize(
    ("reduces", "hours", "expected"),
    [
        (False, Decimal(173), "14.50"),
        (True, None, "14.50"),
        (True, Decimal(0), "14.50"),
        (True, Decimal("86.5"), "7.25"),
        (True, Decimal(173), "0.00"),
        (True, Decimal(500), "0.00"),
    ],
)
def test_the_cut_for_unjustified_absence(
    *, reduces: bool, hours: Decimal | None, expected: str
) -> None:
    """14.50 a day less one 173rd an hour when the clause cuts it, never below zero."""
    spec = _SPEC.model_copy(update={"absence_reduction": reduces})
    day = date(2026, 1, 2)
    paid = spec.pay(_CHAIN, Decimal(173), None, _INJURY, day, day, hours)
    assert paid == Decimal(expected)


def _terms(
    *, hourly: bool, chain: MonthlyPayChain | None, hours: Decimal | None = None
) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=None,
        rates=bundled_repository().load_insured_absence_rates(),
        rules=None,
        hourly_divisor=Decimal(173),
        weekly_hours=Decimal(40),
        permanent=True,
        rule=_CNA,
        rule_version="1",
        paid_by_the_hour=hourly,
        hourly_chain=chain,
        contract_hours=hours,
    )


_PAY = InsuredPay(Decimal(0), Decimal(0), Decimal(0), 27, integration=Decimal(1))


def _clause() -> InjuryRules:
    work = load_ccnl(_CNA).work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    return injury


_RULES = InjuryRules(hourly_integration=_SPEC, provenance=_clause().provenance)
_EVENT = WorkInjuryEvent(injury_on=_INJURY, ended_on=date(2026, 1, 31))
_SPAN = (date(2026, 1, 1), date(2026, 1, 2))


@pytest.mark.parametrize(
    ("chain", "spec", "hours", "last", "expected"),
    [
        (_CHAIN, _SPEC, None, _FIRST, "15.50"),
        (_HOURLY_CHAIN, _HOURLY_SPEC, Decimal(20), date(2026, 1, 3), "18.40"),
    ],
    ids=["standard_hours", "contracted_hours_and_dated_allowance"],
)
def test_a_worker_paid_by_the_hour_adds_the_treatment(
    chain: MonthlyPayChain,
    spec: HourlyInjuryIntegration,
    hours: Decimal | None,
    last: date,
    expected: str,
) -> None:
    """Only post-injury days count: 14.50 for one day at standard hours.

    At 20 hours with the new ITS rate, two days give 12 x (20/7) x 0.2538 x 2
    = 17.40. Both results add to the existing 1.
    """
    clause = _RULES.model_copy(update={"hourly_integration": spec})
    terms = _terms(hourly=True, chain=chain, hours=hours)
    pay, rules = with_hourly_injury(_PAY, clause, terms, _EVENT, (_INJURY, last))

    assert pay.integration == Decimal(expected)
    assert rules is clause


def test_the_stated_absence_cuts_the_treatment() -> None:
    """14.50 less 86.5 hours of 173, half of it, beside the 1 there."""
    event = replace(_EVENT, unjustified_absence_hours_before=Decimal("86.5"))
    spec = _SPEC.model_copy(update={"absence_reduction": True})
    rules = _RULES.model_copy(update={"hourly_integration": spec})
    terms = _terms(hourly=True, chain=_CHAIN)
    pay, _ = with_hourly_injury(_PAY, rules, terms, event, _SPAN)
    assert pay.integration == Decimal("8.25")


@pytest.mark.parametrize(
    ("hourly", "chain"), [(False, _CHAIN), (True, None)], ids=["monthly", "no_chain"]
)
def test_another_worker_has_no_ccnl_treatment(
    hourly: bool, chain: MonthlyPayChain | None
) -> None:
    """The clause is the operai's: the run stays on the statutory amounts."""
    assert with_hourly_injury(
        _PAY, _RULES, _terms(hourly=hourly, chain=chain), _EVENT, _SPAN
    ) == (_PAY, None)


def test_rules_without_the_treatment_are_kept() -> None:
    """No clause, or a clause without coefficients: nothing changes."""
    terms = _terms(hourly=True, chain=_CHAIN)
    plain = _RULES.model_copy(update={"hourly_integration": None})

    assert with_hourly_injury(_PAY, None, terms, _EVENT, _SPAN) == (_PAY, None)
    assert with_hourly_injury(_PAY, plain, terms, _EVENT, _SPAN) == (_PAY, plain)
