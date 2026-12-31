"""Direct checks for alternative injury wage comparators and eligibility."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.injury.integration.rules import (
    daily_reference_top_up,
)
from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.injury.services import net_daily
from italian_payroll_engine.absence.insured.reference.rules import (
    insurer_basis_issues,
    on_february_wage,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.absence.insured.term.models import FixedTermInjury
from italian_payroll_engine.absence.insured.term.policies import with_certified_streak

_ON = date(2026, 3, 5)
_BANDS = (
    InjuryIntegrationBand(day_from=3, rate=Decimal("0.80")),
    InjuryIntegrationBand(day_from=5, rate=Decimal(0)),
)
_PAY = cast(
    "MonthPay",
    SimpleNamespace(
        employee_rate=Decimal("0.10"),
        monthly=Decimal(2600),
        quota=SimpleNamespace(divisor=Decimal(26)),
    ),
)


def _event(**facts: object) -> WorkInjuryEvent:
    """Build only the injury facts read by these calculations.

    Returns:
        The event stub with the stated facts.
    """
    return cast(
        "WorkInjuryEvent",
        SimpleNamespace(**{
            "insurer_net_daily_pay": None,
            "contractual_wage_by_year": None,
            "continuous_work_days_before": None,
            **facts,
        }),
    )


@pytest.mark.parametrize(
    ("flag", "event", "daily"),
    [
        (False, None, 100),
        (True, None, 90),
        (True, _event(), 90),
        (True, _event(insurer_net_daily_pay=Decimal(85)), 85),
    ],
)
def test_net_insurer_daily_basis(
    flag: bool, event: WorkInjuryEvent | None, daily: int
) -> None:
    """Only a net-basis clause uses the certified basis or estimate."""
    assert net_daily(Decimal(100), _PAY, net_basis=flag, event=event) == daily


@pytest.mark.parametrize(
    ("clause", "insured", "certified", "shown"),
    [
        (None, 1, None, False),
        (False, 1, None, False),
        (True, 0, None, False),
        (True, 1, Decimal(90), False),
        (True, 1, None, True),
    ],
)
def test_notice_for_missing_certified_net(
    clause: bool | None, insured: int, certified: Decimal | None, shown: bool
) -> None:
    """An estimated positive net-basis indemnity has a missing-fact notice."""
    rules = (
        None
        if clause is None
        else InjuryRules.model_construct(insurer_net_basis=clause)
    )
    assert (
        bool(
            insurer_basis_issues(
                rules, _event(insurer_net_daily_pay=certified), Decimal(insured)
            )
        )
        is shown
    )


def test_calendar_reference_comparator() -> None:
    """Compare each insured date separately, never carrying a surplus forward."""
    rules = InjuryRules.model_construct(integration_bands=_BANDS)
    days = [_ON + timedelta(days=n) for n in range(2, 6)]
    pay, topped = daily_reference_top_up(
        rules,
        Decimal(100),
        _ON,
        dict(zip(days, map(Decimal, (60, 60, 95, 60)), strict=True)),
    )
    assert pay == 20
    assert topped == {days[1]}


@pytest.mark.parametrize(
    ("member", "wage", "expected"),
    [
        (None, None, "extra_legem_fund_member"),
        (False, None, "contractual_wage_by_year"),
        (False, Decimal(110), None),
    ],
)
def test_conventional_amount_is_not_replaced_by_current_wage(
    member: bool | None, wage: Decimal | None, expected: str | None
) -> None:
    """Missing coverage or wage suppresses the top-up and is reported."""
    terms = cast(
        "InsuredTerms",
        SimpleNamespace(
            pay=_PAY, employer=SimpleNamespace(extra_legem_fund_member=member)
        ),
    )
    rules = InjuryRules.model_construct(
        conventional_wage=True, integration_bands=_BANDS
    )
    held, issues = on_february_wage(
        rules,
        terms,
        _event(contractual_wage_by_year={2026: wage} if wage else None),
        2026,
    )
    assert held is not None
    assert held.reference_daily_wage == wage
    assert [issue.fact for issue in issues] == ([expected] if expected else [])


@pytest.mark.parametrize(
    ("fixed", "apprentice", "minimum", "worked", "pays", "notice"),
    [
        (False, False, 30, None, True, False),
        (True, True, 30, None, True, False),
        (True, False, 0, None, True, False),
        (True, False, 30, 30, True, False),
        (True, False, 30, 29, False, False),
        (True, False, 30, None, False, True),
    ],
)
def test_certified_streak(
    fixed: bool,
    apprentice: bool,
    minimum: int,
    worked: int | None,
    pays: bool,
    notice: bool,
) -> None:
    """Apply the streak requirement only to the scoped fixed-term treatment."""
    terms = cast(
        "InsuredTerms", SimpleNamespace(permanent=not fixed, apprentice=apprentice)
    )
    rules = InjuryRules.model_construct(
        integration_bands=_BANDS,
        fixed_term=FixedTermInjury(
            from_day=31, annual_max_days=45, continuous_work_days=minimum
        ),
    )
    held, issues = with_certified_streak(
        rules, terms, _event(continuous_work_days_before=worked)
    )
    assert held is not None
    assert bool(held.integration_bands) is pays
    assert bool(issues) is notice
