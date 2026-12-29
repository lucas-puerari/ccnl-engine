"""The sickness rules of an employer of the legacy section.

Logistica art. 77: the employer of section two takes its own sickness rules
in place of those of art. 63; any other employer keeps the general ones.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.variant.rules import with_sickness_in_force
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_LOGISTICA = load_ccnl("logistica-trasporto-confetra")
_MONTH = PeriodId(year=2026, month=3)
_ASKED = ["missing_fact:absence", "missing_fact:sickness"]


def _rules(ccnl_id: str, legacy: bool | None) -> object:
    ccnl = with_sickness_in_force(load_ccnl(ccnl_id), _MONTH, legacy)
    assert ccnl.work_rules is not None
    return ccnl.work_rules.sickness_rules


def test_the_legacy_section_takes_its_own_rules() -> None:
    """Section two: the rules of art. 77."""
    assert _LOGISTICA.work_rules is not None
    own = _LOGISTICA.work_rules.legacy_section_sickness_rules
    assert own is not None
    assert _rules("logistica-trasporto-confetra", True) == own


@pytest.mark.parametrize("legacy", [False, None])
def test_any_other_employer_keeps_the_general_rules(legacy: bool | None) -> None:
    """Section one or unstated: the rules of art. 63."""
    assert _LOGISTICA.work_rules is not None
    general = _LOGISTICA.work_rules.sickness_rules
    assert _rules("logistica-trasporto-confetra", legacy) == general


def test_a_ccnl_without_legacy_rules_is_unchanged() -> None:
    """A legacy employer of a CCNL without them keeps the general rules."""
    ccnl = load_ccnl("alimentari-federalimentare")
    assert ccnl.work_rules is not None
    assert _rules("alimentari-federalimentare", True) == ccnl.work_rules.sickness_rules


def _run(month: int, first: date, last: date, legacy: bool | None) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50), legacy_section_applicable=legacy
            ),
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            ccnl_id="logistica-trasporto-confetra",
            roles=frozenset(),
            level_code="4",
            seniority=SeniorityFact(24, date(2026, month, 1), SenioritySource.PAYSLIP),
            opening_state=PeriodState.zero(),
            events=(sickness_episode("e", first, last),),
            category=WorkerCategory.OPERAIO,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _section_issues(result: PeriodResult) -> list[str]:
    return sorted(
        f"{i.code}:{i.capability}"
        for i in result.issues
        if i.fact == "legacy_section_applicable"
    )


@pytest.mark.parametrize(
    ("legacy", "issues"), [(None, _ASKED), (False, []), (True, [])]
)
def test_an_unstated_section_is_a_missing_fact_without_holidays(
    legacy: bool | None, issues: list[str]
) -> None:
    """March 2-13, no holiday: the sections differ, the unstated one is reported.

    Once for the sickness rules and once for the pay of a day (arts. 61, 73).
    """
    result = _run(3, date(2026, 3, 2), date(2026, 3, 13), legacy)
    assert _section_issues(result) == issues


def test_an_unstated_section_pays_the_section_in_force() -> None:
    """The top-up of section one, to the gross; section two tops up the net."""
    top_ups = {
        legacy: sum(
            (
                i.amount
                for i in _run(3, date(2026, 3, 2), date(2026, 3, 13), legacy).pay_items
                if i.item_id.endswith("_intg")
            ),
            Decimal(0),
        )
        for legacy in (None, False, True)
    }
    assert top_ups[None] == top_ups[False] > top_ups[True] > 0


@pytest.mark.parametrize(
    ("legacy", "top_up"), [(False, None), (True, Decimal("24.02")), (None, None)]
)
def test_past_twelve_months_section_two_pays_the_holiday_alone(
    legacy: bool | None, top_up: Decimal | None
) -> None:
    """May 2026, days 377-384 since 20 April 2025: art. 77 pays nothing more.

    Only the holiday of art. 71 c. 5 on 1 May remains for section two:
    INPS pays 66.66% of the seven days, its 180 of 2026 starting anew: 336.24
    of 504.40, and 48.04 of the 72.06 of the holiday, which leave 24.02.  An
    unstated section withholds it and is reported for the sickness rules and
    for the pay of a day.
    """
    result = _run(5, date(2025, 4, 20), date(2026, 5, 8), legacy)
    items = {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }
    assert items.get("intg") == top_up
    assert _section_issues(result) == (_ASKED if legacy is None else [])
