"""Deduction, insurer benefits and contractual treatment of a work injury."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.injury.fund.models import DirectFundOffset
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.payer.models import InjuryAdvanceShare
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import InsuredPay

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_ON = date(2026, 4, 6)
_INSURED = date(2026, 4, 10)
_PAY = MonthPay(
    chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
    quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
    extra_months=0,
    employee_rate=Decimal("0.10"),
)


def _paid(
    first: date,
    last: date,
    rules: InjuryRules,
    *,
    on: date = _ON,
    pay: MonthPay = _PAY,
    event: WorkInjuryEvent | None = None,
    stated_ratei: Decimal | None = None,
) -> InsuredPay:
    """Value a dated slice at EUR 100 a day before contributions and ratei.

    Returns:
        The injury amounts for the slice.
    """
    return injury_pay(
        first,
        last,
        on,
        pay,
        Decimal(260),
        Decimal(60),
        load_insured_absence_rates().injury,
        rules,
        stated_ratei=stated_ratei,
        event=event,
    )


@pytest.mark.parametrize(
    ("first", "days"), [(date(2026, 4, 4), 1), (date(2026, 4, 5), 0)]
)
def test_insurer_liability_ends_before_the_month_anniversary(
    first: date, days: int
) -> None:
    """March 5 plus one month makes April 4 the last day at EUR 60."""
    rules = InjuryRules(insurer_until_months=1, provenance=_SOURCE)
    paid = _paid(first, date(2026, 4, 6), rules, on=date(2026, 3, 5))
    assert (paid.days, paid.indemnity) == (days, Decimal(60) * days)


def test_a_whole_pay_waiting_rest_day_is_included() -> None:
    """A normally free Saturday is deducted and repaid at the full CCNL rate."""
    friday, saturday = date(2026, 4, 10), date(2026, 4, 11)
    pay = replace(_PAY, quota=replace(_PAY.quota, days_off=frozenset({5})))
    rules = InjuryRules(waiting_shares=(Decimal(1),), provenance=_SOURCE)
    paid = _paid(friday, saturday, rules, on=friday, pay=pay)
    assert (paid.deduction, paid.carenza) == (Decimal(100), Decimal(100))


def test_a_whole_pay_waiting_day_takes_its_equivalent_week_day() -> None:
    """A reported Friday and its inferred Saturday are both worth EUR 100."""
    thursday, friday, saturday = (date(2026, 4, day) for day in (9, 10, 11))
    pay = replace(
        _PAY, quota=replace(_PAY.quota, ordinary_days={friday: (friday, saturday)})
    )
    rules = InjuryRules(waiting_shares=(Decimal(1),), provenance=_SOURCE)
    paid = _paid(thursday, friday, rules, on=thursday, pay=pay)
    assert (paid.deduction, paid.carenza) == (Decimal(200), Decimal(200))


def test_flat_top_up_uses_the_equivalent_week_pay_after_carenza() -> None:
    """Subtract the rounded Monday-Wednesday slice from Monday-Friday."""
    prior, on = date(2026, 3, 6), date(2026, 3, 8)
    mon, tue, wed, thu, fri, sat = (date(2026, 3, day) for day in range(9, 15))
    pay = replace(
        _PAY,
        chain=replace(_PAY.chain, base=Decimal("2600.13")),
        quota=replace(
            _PAY.quota,
            ordinary_days={
                prior: (prior,),
                mon: (mon,),
                tue: (tue,),
                wed: (wed,),
                thu: (thu,),
                fri: (fri, sat),
            },
        ),
    )
    rules = InjuryRules(
        integration_rate=Decimal(1), insurer_daily_divisor=26, provenance=_SOURCE
    )
    # Each quota is 100.005. The earlier Friday already took 100.01.
    # Through this Friday: 700.04; through Wednesday: 400.02.
    # The target is 300.02, less two INAIL shares of 60.003 rounded to 120.01.
    assert _paid(on, fri, rules, on=on, pay=pay).integration == Decimal("180.01")


@pytest.mark.parametrize(
    ("last", "room", "carenza", "integration"),
    [
        pytest.param(date(2026, 4, 9), 280, 168, 0, id="waiting-only"),
        pytest.param(_INSURED, 380, 180, 20, id="first-insured-day"),
    ],
)
def test_deduction_adjustment_applies_to_the_last_pay_stage(
    last: date, room: int, carenza: int, integration: int
) -> None:
    """The EUR 20 deduction cap reduces only the final stage's wage base."""
    rules = InjuryRules(integration_rate=Decimal(1), provenance=_SOURCE)
    # Without INAIL: 60% of 280. With INAIL: 60% of 300, then 80 less 60.
    paid = _paid(_ON, last, rules, pay=replace(_PAY, room=Decimal(room)))
    assert (paid.carenza, paid.integration) == (Decimal(carenza), Decimal(integration))


def test_average_top_up_uses_the_certified_net_basis_and_is_grossed_up() -> None:
    """INAIL pays 60% of EUR 81; gross up the remaining EUR 32.40 by 0.90."""
    rules = InjuryRules(
        average_pay=True,
        integration_rate=Decimal(1),
        insurer_net_basis=True,
        provenance=_SOURCE,
    )
    event = WorkInjuryEvent(_ON, _INSURED, insurer_net_daily_pay=Decimal(81))
    paid = _paid(_INSURED, _INSURED, rules, event=event)
    assert (paid.indemnity, paid.integration) == (Decimal("48.60"), Decimal(36))


def test_withheld_ratei_do_not_enter_the_insurer_comparator() -> None:
    """The statutory 60% applies to EUR 100, excluding the stated EUR 20."""
    rules = InjuryRules(extra_months_withheld=True, provenance=_SOURCE)
    paid = _paid(_INSURED, _INSURED, rules, stated_ratei=Decimal(20))
    assert paid.indemnity == Decimal(60)


def test_topped_up_days_survive_a_separately_netted_band() -> None:
    """The EUR 60 indemnity leaves EUR 40 due Friday and covers Saturday."""
    rules = InjuryRules(
        integration_bands=(
            InjuryIntegrationBand(day_from=4, rate=Decimal(1)),
            InjuryIntegrationBand(day_from=5, rate=Decimal("0.50")),
        ),
        provenance=_SOURCE,
    )
    paid = _paid(_INSURED, date(2026, 4, 11), rules)
    assert paid.topped_up == frozenset({_INSURED})


def test_fund_limit_counts_from_the_first_insured_day() -> None:
    """A one-day fund cap offsets Friday, leaving EUR 30 + EUR 40 due."""
    last = date(2026, 4, 11)
    rules = InjuryRules(
        integration_rate=Decimal(1),
        direct_fund_offset=DirectFundOffset(
            effective_from=_ON,
            daily_cap=Decimal(10),
            target_share=Decimal("0.80"),
            annual_days=1,
            surgery_annual_days=1,
            provenance=_SOURCE,
        ),
        provenance=_SOURCE,
    )
    event = WorkInjuryEvent(_ON, last, direct_fund_payment="ordinary")
    assert _paid(_INSURED, last, rules, event=event).integration == Decimal(70)


def test_only_the_contractual_share_of_indemnity_is_advanced() -> None:
    """An 80% advance of the EUR 60 indemnity is EUR 48."""
    rules = InjuryRules(
        advanced=True,
        advanced_shares=(InjuryAdvanceShare(day_from=1, share=Decimal("0.80")),),
        provenance=_SOURCE,
    )
    assert _paid(_INSURED, _INSURED, rules).advanced_part == Decimal(48)
