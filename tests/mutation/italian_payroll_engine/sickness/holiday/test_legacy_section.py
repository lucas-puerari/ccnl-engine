"""Conditional legacy-section holiday pay during sickness."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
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
from italian_payroll_engine.sickness.holiday.rules import (
    covered_target_holidays,
    legacy_section_issue,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire


@pytest.mark.parametrize(
    ("slug", "level", "one", "two"),
    [
        (
            "logistica-trasporto-confetra",
            "4",
            {"abs": "504.60", "inps": "336.37"},
            {"abs": "498.14", "inps": "332.06", "intg": "136.24"},
        ),
        (
            "logistica-trasporto-confetra-viaggiante",
            "B3",
            {"abs": "548.28", "inps": "365.48"},
            {"abs": "541.25", "inps": "360.80", "intg": "25.78"},
        ),
    ],
)
def test_legacy_section_holiday_in_sickness(
    slug: str, level: str, one: dict[str, str], two: dict[str, str]
) -> None:
    """May 1-8, at two-thirds INPS: six days at 1/22, seven at 1/26.

    Section one divides by 22 the Mondays to Fridays (art. 61 c. 3), section
    two by 26 the Mondays to Saturdays (art. 73 c. 5): 1,850.23 x 7 / 26 =
    498.14, and x 6 / 22 504.60, a stretch of one day and one of five; 2,010.36
    x 7 / 26 = 541.25 and x 6 / 22 = 548.28.
    Non-travelling: the employer of section two takes the sickness of art.
    77 c. 8, the whole net pay for the first six months, so days 121-128
    are topped up in full (136.24), the holiday of art. 71 c. 5 within it.
    Travelling: 541.25 / 7 = 77.32, 360.80 / 7 = 51.54,
    and 77.32 - 51.54 = 25.78. Without eligibility no top-up is due.
    """
    for fact in (False, True, None):
        result = calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(
                    headcount=Headcount(50), legacy_section_applicable=fact
                ),
                period_id=PeriodId(2026, 5),
                payment_date=date(2026, 5, 27),
                ccnl_id=slug,
                roles=frozenset(),
                level_code=level,
                seniority=new_hire(2026),
                opening_state=PeriodState.zero(),
                events=(
                    sickness_episode("2026-01-01", date(2026, 1, 1), date(2026, 5, 8)),
                ),
                category=WorkerCategory.OPERAIO,
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        items = {
            item.item_id.rsplit("_", 1)[1]: item.amount
            for item in result.pay_items
            if "_evt" in item.item_id
        }
        expected = two if fact else one
        assert items == {code: Decimal(value) for code, value in expected.items()}
        blockers = [
            issue
            for issue in result.issues
            if issue.fact == "legacy_section_applicable"
        ]
        asked = [(b.code, b.capability) for b in blockers]
        assert sorted(asked) == (
            [("missing_fact", "absence"), ("missing_fact", "sickness")]
            if fact is None
            else []
        )


@pytest.mark.census("logistica-trasporto-confetra")
def test_injury_holiday_uses_same_employer_condition() -> None:
    """For May 1, the injury target is 100%; without the fact it is absent."""
    contract = load_ccnl("logistica-trasporto-confetra")
    assert contract.work_rules is not None
    insured = contract.work_rules.insured_absence
    assert insured is not None
    assert insured.injury is not None
    target = insured.injury.holiday
    assert target is not None
    assert target.rate == Decimal(1)
    calendar = load_national_holidays()
    for fact in (False, True, None):
        employer = EmployerProfile(
            headcount=Headcount(50), legacy_section_applicable=fact
        )
        covered = covered_target_holidays(target, calendar, 2026, employer)
        assert (date(2026, 5, 1) in covered) is (fact is True)
        issue = legacy_section_issue(
            target,
            calendar,
            date(2026, 5, 1),
            date(2026, 5, 1),
            employer,
            "workplace_injury",
        )
        assert (issue is not None) is (fact is None)
        if issue is not None:
            assert issue.code == "missing_fact"
            assert issue.capability == "workplace_injury"


def test_injury_event_reports_unknown_legacy_section() -> None:
    """A May 1 injury overlap needs known section-two eligibility."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 5),
            payment_date=date(2026, 5, 27),
            ccnl_id="logistica-trasporto-confetra",
            roles=frozenset(),
            level_code="4",
            seniority=new_hire(2026),
            opening_state=PeriodState.zero(),
            events=(WorkInjuryEvent(date(2026, 4, 27), date(2026, 5, 8)),),
            category=WorkerCategory.OPERAIO,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert any(
        issue.code == "missing_fact"
        and issue.fact == "legacy_section_applicable"
        and issue.capability == "workplace_injury"
        for issue in result.issues
    )
