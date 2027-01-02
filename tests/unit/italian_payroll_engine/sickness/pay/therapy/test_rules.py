"""Art. 43 uses the Art. 58 target only on the certified treatment dates."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.pay.therapy.rules import (
    alternate_basis_days,
    therapy_monthly_pay,
)
from italian_payroll_engine.sickness.services import sickness_terms
from tests.unit.italian_payroll_engine.working_time.category.builders import context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_THERAPY = SicknessEpisode(
    "s",
    date(2026, 3, 10),
    date(2026, 3, 12),
    excluded_comporto_days=(date(2026, 3, 11),),
)


def _context(ccnl: str, level: str, weekly: int, full_time: int) -> RunContext:
    ctx = context(ccnl, level, _THERAPY)
    request = replace(
        ctx.request,
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(full_time)),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_a_certified_therapy_day_splits_identically_treated_waiting_days() -> None:
    """Ordinary €61.91, protected €57.94, ordinary €61.91; same deduction."""
    first, certified, last = (date(2026, 3, n) for n in (10, 11, 12))
    illness = SicknessEpisode("s", first, last, excluded_comporto_days=(certified,))
    ctx = context(
        "sanita-privata-aiop-aris", "A1", illness, roles=frozenset({"radiation_risk"})
    )
    terms = sickness_terms(ctx)
    assert terms.therapy_monthly_pay == Decimal("1506.44")
    pay = episode_pay(illness, (first, last), terms)
    assert pay is not None
    assert [(s.first, s.last) for s in pay.segments] == [
        (d, d) for d in (first, certified, last)
    ]
    assert pay.carenza == Decimal("181.76")
    assert pay.absence == Decimal("185.74")
    assert pay.inps == 0


def test_a_part_timer_has_the_basis_of_the_hours_worked() -> None:
    """A1 full time is 1506.44 (no role); half the hours, half of it."""
    rules = sickness_terms(context("sanita-privata-aiop-aris", "A1", _THERAPY)).rules
    assert rules is not None
    ctx = _context("sanita-privata-aiop-aris", "A1", 18, 36)
    assert therapy_monthly_pay(ctx, rules.ccnl) == Decimal("753.22")


def test_a_basis_without_a_divisor_is_refused_as_the_certified_days() -> None:
    """Commercio's divisor is the one of 40 hours, not 30: dated on the 1st."""
    rules = sickness_terms(context("sanita-privata-aiop-aris", "A1", _THERAPY)).rules
    assert rules is not None
    with pytest.raises(MissingRuleError) as error:
        therapy_monthly_pay(
            _context("commercio-confcommercio", "4", 30, 30), rules.ccnl
        )
    assert (error.value.feature, error.value.as_of) == ("sickness", date(2026, 3, 1))
    assert str(error.value).endswith("of 30 hours, whose divisor is not modelled")
    assert error.value.remediation is None


def test_stated_therapy_days_cannot_replace_the_missing_hourly_base() -> None:
    """The certified dates are present even when the agreement lacks a base."""
    rules = sickness_terms(context("sanita-privata-aiop-aris", "A1", _THERAPY)).rules
    assert rules is not None
    ctx = context("afam-aran", "OPERATORE", _THERAPY)
    with pytest.raises(MissingRuleError) as error:
        therapy_monthly_pay(ctx, rules.ccnl)
    assert (error.value.feature, error.value.as_of) == ("sickness", date(2026, 3, 1))
    assert str(error.value).endswith(
        ": the CCNL (ccnl/afam-aran) has no verified hourly base"
    )
    assert error.value.remediation is None


def test_without_another_basis_no_date_uses_one() -> None:
    """The certified days matter only to the clause that sets another basis."""
    assert alternate_basis_days(None, _THERAPY) == frozenset()
    assert alternate_basis_days(Decimal("1506.44"), _THERAPY) == {date(2026, 3, 11)}
