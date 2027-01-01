"""Cooperative agricole art. 12 c): the cassa extra legem or the employer pays.

A member employer posts no integration (the cassa pays the worker outside
the payroll), a non-member pays it, an unstated membership posts none with
a ``missing_fact`` blocker.  Five sick days from Monday 6 July 2026 on a
synthetic contractual daily wage of EUR 80: waiting days 3 x 0.80 x 80 =
192.00 for both the OTI and the OTD.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    WorkerCategory,
)
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.fund.rules import (
    MEMBER_FACT,
    fund_issues,
    fund_rules,
)
from italian_payroll_engine.sickness.pay.handlers import EpisodePay

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_CCNL = "cooperative-consorzi-agricoli"
_AGRI = "operai-agricoli-florovivaisti"
_MONDAY = date(2026, 7, 6)


def _operai() -> SicknessRules:
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    return work.sickness_rules_by_category[WorkerCategory.OPERAIO]


@pytest.mark.parametrize("member", [None, False, True])
def test_the_daily_share_of_a_florovivaista(member: bool | None) -> None:
    """Art. 62: of the employer, unless the province has a cassa pay its members."""
    work = load_ccnl(_AGRI).work_rules
    assert work is not None
    rules = work.subsector_rules["florovivaisti"].sickness_rules
    assert rules is not None
    found, unstated = fund_rules(rules, member)
    assert found is not None
    assert unstated is False
    shares = (found.annual_daily_share, found.fixed_term_daily_share)
    kept = (rules.annual_daily_share, rules.fixed_term_daily_share)
    assert kept[0] == Decimal("0.25")
    assert shares == ((None, None) if member else kept)
    assert found.inps_regime == rules.inps_regime


def test_a_non_member_keeps_the_rule() -> None:
    """``False``: the employer pays the 80% itself."""
    rules = _operai()
    assert fund_rules(rules, member=False) == (rules, False)


@pytest.mark.parametrize(("member", "unstated"), [(True, False), (None, True)])
def test_a_member_or_an_unstated_one_pays_no_integration(
    member: bool | None, unstated: bool
) -> None:
    """``True`` or ``None``: no carenza, no integration, no wage base."""
    paid, flagged = fund_rules(_operai(), member=member)
    assert paid is not None
    assert (
        paid.carenza_integration_rate,
        paid.full_pay_integration_rate,
        paid.reference_wage_base,
    ) == (Decimal(0), Decimal(0), False)
    assert flagged is unstated


def test_a_rule_without_a_cassa_ignores_the_membership() -> None:
    """A rule no cassa pays, or none: unchanged whatever the fact."""
    plain = _operai().model_copy(update={"extra_legem_fund": False})
    assert fund_rules(plain, member=None) == (plain, False)
    assert fund_rules(None, member=None) == (None, False)


def _pay(kind: SickDayKind) -> EpisodePay:
    segment = SickDaySegment(_MONDAY, _MONDAY, 1, kind, Decimal(0), Decimal(0))
    return EpisodePay((segment,), (Decimal(1),))


@pytest.mark.parametrize("kind", [SickDayKind.CARENZA, SickDayKind.INDEMNIFIED])
def test_an_unstated_membership_blocks_a_covered_day(kind: SickDayKind) -> None:
    """A waiting or indemnified day: a missing_fact blocker."""
    (issue,) = fund_issues(_pay(kind), unstated=True)
    assert (issue.code, issue.fact, issue.status.value, issue.blocks) == (
        "missing_fact",
        MEMBER_FACT,
        "incomplete",
        True,
    )
    assert issue.capability == "sickness"
    assert fund_issues(_pay(kind), unstated=False) == ()


@pytest.mark.parametrize(
    "kind", [SickDayKind.BEYOND_COMPORTO, SickDayKind.FIXED_TERM_LIMIT]
)
def test_a_day_the_ccnl_does_not_cover_needs_no_membership(kind: SickDayKind) -> None:
    """Past the comporto or the fixed-term days: nothing to block."""
    assert fund_issues(_pay(kind), unstated=True) == ()


def test_the_membership_must_be_a_bool() -> None:
    """A string is rejected."""
    with pytest.raises(InvalidInputError):
        EmployerProfile(headcount=Headcount(10), extra_legem_fund_member="yes")  # type: ignore[arg-type]
