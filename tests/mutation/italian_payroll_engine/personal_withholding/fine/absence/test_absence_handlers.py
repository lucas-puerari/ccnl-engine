"""The fine for an unjustified absence in the run (Turismo art. 139 c. 2).

Level 4 in March 2026, 1,660.69: a day is a 26th, 63.8727, and an hour a 172nd.
One day caps the fine at 5%, 3.19; the three hours of art. 138 are 28.97 and
the four of the law 38.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.personal_withholding.fine.rules import (
    CcnlFineCap,
    ccnl_cap,
    lower_cap,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.personal_withholding.fine.models import FineCap
    from italian_payroll_engine.working_time.hourly.policies import HourlyBase

pytestmark = pytest.mark.census("turismo-federalberghi")

_DAY = date(2026, 3, 10)


def _fined(
    amount: str, absence: bool | None, days: int | None = None
) -> tuple[CalculationDecision, list[CalculationIssue]]:
    fine = DisciplinaryFineEvent(_DAY, Decimal(amount), absence, days)
    result = run("regular", 3, events=(fine,))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
    return decision, [i for i in result.issues if i.capability == "disciplinary_fine"]


def test_five_days_stop_at_the_three_hours() -> None:
    """Half a day of pay is 31.94: the ceiling, 28.97, comes first."""
    decision, issues = _fined("30", True, 5)

    assert decision.amount == Decimal("28.97")
    assert decision.source is not None
    assert decision.source.page == "130"
    assert decision.inputs == {
        "fine": Decimal(30),
        "withheld": Decimal("28.97"),
        "cap_hours": Decimal(4),
        "cap": Decimal("38.62"),
        "ccnl_cap_hours": Decimal(3),
        "ccnl_cap": Decimal("28.97"),
    }
    (issue,) = issues
    assert issue.message == (
        "the fine of 30 exceeds 3 hours of pay, 28.97 (CCNL): 28.97 is withheld "
        "and 1.03 is not"
    )


def _clause(rule: str, ceiling: str | None) -> CcnlFineCap:
    work = load_ccnl(MAIN).work_rules
    assert work is not None
    (hours,) = work.fine_caps
    ceilings = None if ceiling is None else _share(hours, ceiling)
    return CcnlFineCap(_share(hours, rule), ceiling=ceilings)


def _share(cap: FineCap, share: str) -> FineCap:
    return cap.model_copy(update={"hours": None, "daily_share": Decimal(share)})


@pytest.mark.parametrize(
    ("rule", "ceiling", "used", "amount"),
    [
        ("0.5", None, "0.5", "50.00"),
        ("0.5", "0.4", "0.4", "40.00"),
        ("0.5", "0.6", "0.5", "50.00"),
    ],
)
def test_the_lower_of_the_two_caps(
    rule: str, ceiling: str | None, used: str, amount: str
) -> None:
    """A day of 100: the ceiling counts only when it is below the rule."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    base = cast("HourlyBase", SimpleNamespace(monthly=Decimal(2600)))
    event = DisciplinaryFineEvent(_DAY, Decimal(60), True, 5)

    cap, found = lower_cap(_clause(rule, ceiling), event, terms, base)

    assert cap.daily_share == Decimal(used)
    assert found == Decimal(amount)


def test_a_cap_without_a_day_of_pay_is_left_open() -> None:
    """The rule and no amount, whatever the ceiling."""
    base = cast("HourlyBase", SimpleNamespace(monthly=Decimal(2600)))
    event = DisciplinaryFineEvent(_DAY, Decimal(60), True, 5)

    cap, found = lower_cap(_clause("0.5", "0.4"), event, HourlyTerms(), base)

    assert (cap.daily_share, found) == (Decimal("0.5"), None)


def test_past_the_bands_the_ceiling_is_the_only_cap() -> None:
    """Six days: the three hours are the rule, and nothing is left to ask."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), True, 6), terms)

    assert cap is not None
    assert cap.rule.hours == Decimal(3)
    assert (cap.absence_rule, cap.ceiling) == (None, None)


@pytest.mark.parametrize(
    ("absence", "fact", "asked"),
    [
        (None, "unjustified_absence", "whether the fine of 3.20 is one"),
        (True, "absence_days", "its days"),
    ],
)
def test_a_cent_above_one_day_asks_for_the_missing_fact(
    absence: bool | None, fact: str, asked: str
) -> None:
    """3.19 needs no answer, 3.20 does; both are withheld."""
    decision, issues = _fined("3.20", absence)

    assert decision.amount == Decimal("3.20")
    (issue,) = issues
    assert (issue.code, issue.fact, issue.blocks) == (
        "disciplinary_fine_reason_unstated",
        fact,
        False,
    )
    assert issue.message == (
        "the CCNL caps the fine for an unjustified absence at 5% of a day of pay, "
        f"3.19, and the event does not say {asked}: state "
        f"DisciplinaryFineEvent.{fact}"
    )
    assert _fined("3.19", absence)[1] == []


@pytest.mark.parametrize(
    ("absence", "one_day"), [(None, "0.05"), (True, "0.05"), (False, None)]
)
def test_the_three_hours_hold_until_the_days_are_stated(
    absence: bool | None, one_day: str | None
) -> None:
    """The cap of one day stands beside them, unless the fine is another."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), absence), terms)

    assert cap is not None
    assert cap.rule.hours == Decimal(3)
    share = None if cap.absence_rule is None else cap.absence_rule.daily_share
    assert share == (None if one_day is None else Decimal(one_day))


def test_the_stated_days_have_the_three_hours_as_the_ceiling() -> None:
    """Two days, a tenth of a day of pay, and nothing to ask."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), True, 2), terms)

    assert cap is not None
    assert (cap.rule.hours, cap.rule.daily_share) == (None, Decimal("0.10"))
    assert cap.absence_rule is None
    assert cap.ceiling is not None
    assert cap.ceiling.hours == Decimal(3)


@pytest.mark.parametrize("absence", [None, False])
def test_the_days_need_an_unjustified_absence(absence: bool | None) -> None:
    """They say nothing of another fine."""
    with pytest.raises(InvalidInputError) as raised:
        DisciplinaryFineEvent(_DAY, Decimal(5), absence, 2)
    assert raised.value.field == "DisciplinaryFineEvent.absence_days"
    assert raised.value.feature == "disciplinary_fine"
    assert str(raised.value).startswith(
        "DisciplinaryFineEvent.absence_days are those of an unjustified_absence"
    )
