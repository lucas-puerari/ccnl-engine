"""The continuous work a fixed-term daily supplement needs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.issue.daily_share.rules import daily_share_issues
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present

_EPISODE = SicknessEpisode("sample", date(2026, 3, 9), date(2026, 3, 13))
_PAY = EpisodePay((), (Decimal(0),))


def _terms() -> SicknessTerms:
    work = present(load_ccnl("cooperative-consorzi-agricoli").work_rules)
    clause = present(work.sickness_rules_by_role["florovivaista"])
    rules = SickPayRules(load_sick_pay_rates(), True, clause)
    return SicknessTerms(rules=rules, fixed_term=True)


@pytest.mark.parametrize(
    ("days", "recognized", "codes", "fact"),
    [
        (
            None,
            None,
            ["sickness_continuous_work_unknown"],
            "continuous_work_days_before",
        ),
        # Recognition alone does not establish a qualifying work streak.
        (
            None,
            True,
            ["sickness_continuous_work_unknown"],
            "continuous_work_days_before",
        ),
        # Refused by INPS: no supplement whatever the days.
        (None, False, [], None),
        # Stated and short: no supplement, nothing to ask.
        (0, None, [], None),
        # Art. 62: 30 continuous work days at the same employer.
        (29, None, [], None),
        (30, None, ["sickness_recognition_unknown"], "inps_recognized"),
    ],
)
def test_the_days_are_asked_only_when_they_could_pay(
    days: int | None, recognized: bool | None, codes: list[str], fact: str | None
) -> None:
    """The streak comes before the recognition."""
    episode = replace(
        _EPISODE, continuous_work_days_before=days, inps_recognized=recognized
    )

    issues = daily_share_issues(episode, _PAY, _terms())

    assert [issue.code for issue in issues] == codes
    for issue in issues:
        assert (issue.fact, issue.blocks) == (fact, True)
        assert (issue.status, issue.capability, issue.cause) == (
            CalculationStatus.PROVISIONAL,
            "sickness",
            IssueCause.FACT,
        )
        if fact == "continuous_work_days_before":
            assert issue.message == (
                "State certified continuous work days with this employer "
                "before sickness."
            )
