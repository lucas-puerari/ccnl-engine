"""The holiday clause of an employer of a legacy section, and its missing fact.

Logistica 3rd Super, a worker hired in 2026: 1970.37 and 30.00 of EPA are
2000.37 a month, 90.93 on a 22nd and 76.94 on a 26th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.rules import clause_of
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_CCNL = "logistica-trasporto-confetra"


def _month(month: int, legacy: bool | None) -> tuple[Decimal, list[str], list[str]]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            ccnl_id=_CCNL,
            level_code="3S",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    paid = sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday")),
        Decimal(0),
    )
    issues = [
        i
        for i in result.issues
        if i.capability == "sunday_holiday" and i.fact == "legacy_section_applicable"
    ]
    assert all(i.blocks and i.code == "missing_fact" for i in issues)
    days = [str(d.inputs["days"]) for d in result.decisions if "days" in d.inputs]
    return paid, days, [i.message for i in issues]


@pytest.mark.parametrize(
    ("legacy", "month", "quota"),
    [
        (False, 4, "90.93"),
        (True, 4, "0"),
        (False, 11, "90.93"),
        (True, 11, "76.94"),
    ],
)
def test_a_stated_section_takes_its_clause(
    legacy: bool, month: int, quota: str
) -> None:
    """Saturday 25 April and Sunday 1 November 2026."""
    paid, _, messages = _month(month, legacy)

    assert paid == Decimal(quota)
    assert messages == []


@pytest.mark.parametrize("month", [4, 11], ids=["saturday", "sunday"])
def test_an_unstated_section_pays_the_one_in_force(month: int) -> None:
    """90.93 is paid and the message names it."""
    paid, _, messages = _month(month, None)

    assert paid == Decimal("90.93")
    message = (
        "the CCNL pays the holidays of the month on a Saturday, a Sunday or "
        "another holiday by the section of the employer "
        "(EmployerProfile.legacy_section_applicable), which is not stated: the "
        "run pays 90.93, the quota of the section in force, where the legacy "
        "one owes another amount or none"
    )
    assert messages == [message]


def test_a_month_without_a_quota_needs_no_section() -> None:
    """2 June 2026 is a Tuesday."""
    assert _month(6, None) == (Decimal(0), [], [])


def test_the_clause_of_the_section() -> None:
    """The legacy clause only for an employer that states it, where there is one."""

    def clause(ccnl_id: str, legacy: bool | None) -> object:
        ccnl = load_ccnl(ccnl_id)
        return clause_of(
            SimpleNamespace(  # type: ignore[arg-type]
                contract=SimpleNamespace(ccnl=ccnl),
                request=SimpleNamespace(
                    employer=SimpleNamespace(
                        legacy_section_applicable=legacy, subsector=None
                    ),
                    roles=None,
                ),
                worker_category=None,
            )
        )

    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.sunday_holidays is not None
    own = work.sunday_holidays
    assert clause(_CCNL, None) == own
    assert clause(_CCNL, False) == own
    assert clause(_CCNL, True) == own.legacy_section
    cement = "cemento-calce-gesso-industria"
    assert clause(cement, True) == clause(cement, None)
