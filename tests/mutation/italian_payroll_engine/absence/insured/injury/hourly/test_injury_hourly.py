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
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.absence.insured.injury.hourly.rules import (
    HourlyInjuryBand,
    HourlyInjuryIntegration,
    with_hourly_injury,
)
from italian_payroll_engine.absence.insured.models import InjuryRules
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_CNA = "edilizia-artigianato-cna"
_ANCPL = "edilizia-cooperative-ancpl"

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


def _terms(*, hourly: bool, chain: MonthlyPayChain | None) -> InsuredTerms:
    return cast(
        "InsuredTerms",
        SimpleNamespace(
            paid_by_the_hour=hourly,
            hourly_chain=chain,
            hourly_divisor=Decimal(173),
            contract_hours=None,
        ),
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


def test_a_worker_paid_by_the_hour_adds_the_treatment() -> None:
    """Day 1 of the span after the injury day: 14.50 beside the 1 there."""
    pay, rules = with_hourly_injury(
        _PAY, _RULES, _terms(hourly=True, chain=_CHAIN), _EVENT, _SPAN
    )

    assert pay.integration == Decimal("15.50")
    assert rules is _RULES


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


def _injury(
    ccnl: str, category: WorkerCategory = WorkerCategory.OPERAIO
) -> PeriodResult:
    employment = Employment(
        ccnl_id=ccnl,
        level_code="3" if category is WorkerCategory.OPERAIO else "7",
        category=category,
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
        tfr_treasury_fund=False,
    )
    hours = (
        ContributableHours(Decimal(0)) if category is WorkerCategory.OPERAIO else None
    )
    return regular_period(
        employment=employment,
        current_year=employment_only(),
        ordinary_hours_worked=hours,
        events=(WorkInjuryEvent(_INJURY, date(2026, 1, 31)),),
        employer=EmployerProfile(
            provincial_pay_element=False, headcount=Headcount(10), cigs_indotto=False
        ),
    )


def _items(result: PeriodResult) -> dict[str, Decimal]:
    prefix = "2026-01-regular_evt0_"
    return {
        i.item_id.removeprefix(prefix): i.amount
        for i in result.pay_items
        if i.item_id.startswith(prefix)
    }


@pytest.mark.census("edilizia-cooperative-ancpl")
@pytest.mark.census("edilizia-artigianato-cna")
@pytest.mark.parametrize(
    ("ccnl", "intg"),
    [(_CNA, "489.05"), (_ANCPL, "430.36"), ("edilizia-ance", "479.53")],
    ids=["cna", "ancpl", "ance"],
)
def test_a_month_of_injury_pays_the_coefficients(ccnl: str, intg: str) -> None:
    """Injury on Thursday 1 January, inability to the 31st, level 3.

    CNA (1,426.72 + 517.85) / 173 = 11.240289 an hour, days 1-30 at
    0.2538 on 40 / 7 hours: 11.240289 x 5.714286 x 0.2538 x 30 = 489.05.
    ANCE (1,387.56 + 519.16) / 173 = 11.021503: 479.53.  ANCPL from day 4,
    5 to 31 January, 27 days: (1,381.81 + 519.54) / 173 = 10.990462,
    430.36; the cooperative advances the INAIL indemnity.
    """
    result = _injury(ccnl)
    items = _items(result)

    assert items["intg"] == Decimal(intg)
    assert ("inail" in items) is (ccnl == _ANCPL)
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}


def test_an_impiegato_injury_takes_its_own_clause() -> None:
    """The coefficients are the operai's: an impiegato (level 7) takes art. 67.

    The waiting days stay whole (130.12).  The INAIL day of the
    impiegato is 2,813.76 / 173 x 40 / 6 x 14 / 12 = 126.50, 27 days at 60%
    2,049.33: 2,732.44 taken off, less 130.12 and 2,049.33, are 552.99.
    """
    items = _items(_injury(_CNA, WorkerCategory.IMPIEGATO))

    assert (items["crnz"], items["intg"]) == (Decimal("130.12"), Decimal("552.99"))


def test_ance_takes_the_provincial_its_into_the_base() -> None:
    """Alessandria, level 3: ITS 1.50 an hour beside 11.021503.

    12.521503 x 5.714286 x 0.2538 x 30 = 544.79: the injury base names no
    mensa.  The injury days earn the Cassa Edile on its own base, the
    Totale 1 of the table with the mensa of 0.40 and the EDR of 0.059711,
    12.981214 an hour: Friday 2 January (day 1) 8 hours, 103.85 at 18.5% =
    19.21; the 19 working days from day 4, 152 hours, 1,973.14 at 7.4% = 146.01.
    """
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="3",
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(10)
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(0)),
                work_province="IT-AL",
                events=(WorkInjuryEvent(_INJURY, date(2026, 1, 31)),),
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
            current_year=employment_only(),
        )
    )
    items = _items(result)

    assert items["intg"] == Decimal("544.79")
    assert items["cassa_edile_injury0"] == Decimal("19.21")
    assert items["cassa_edile_injury1"] == Decimal("146.01")
    (decision,) = [
        d for d in result.decisions if d.reason_code == "ccnl_treatment_applied"
    ]
    assert decision.source is not None
    assert decision.source.page == "52-53"
