"""A top-up paid beside the INPS indemnity, up to the whole pay, by the child's age.

Legno arredamento art. 43 (renewal of 2026, PDF p. 36): "una integrazione a carico
dell'azienda pari al 30% della retribuzione [...] utilizzabile fino al sesto anno
di vita del bambino", the sum with INPS "non potrà superare il 100%".  On 3,000 a
month the day is 100; INPS pays on 110, the ratei included.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.parental.handlers import (
    _handle_parental_leave,
)
from italian_payroll_engine.absence.insured.parental.hourly.handlers import (
    _handle_hourly_parental,
)
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalTopUp,
    rule_for_child,
    stated_rule,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    event_context,
    insured_request,
)
from tests.unit.italian_payroll_engine.absence.insured.parental.test_handlers import (
    _clause_context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect

_STANDARD = Decimal("0.3")
_PAY = MonthPay(
    MonthlyPayChain(Decimal(3000), Decimal(0), ()),
    DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    0,
    Decimal(0),
)
_RULE = ParentalTopUp.model_validate({
    "rate": "0.3",
    "covers_unindemnified": True,
    "of_monthly_pay": True,
    "added_to_insurer": True,
    "child_age_years": 6,
    "provenance": {"status": "missing"},
})
_MONDAY, _TUESDAY = date(2026, 3, 9), date(2026, 3, 10)
_LEAVE = ParentalLeaveEvent(
    _MONDAY,
    _TUESDAY,
    date(2020, 3, 10),
    ParentalLeaveTaken(0, 0, 0),
    parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
)


@pytest.mark.parametrize(
    ("insurer", "due"),
    [("0", "30"), ("0.3", "30"), ("0.6", "30"), ("0.8", "12"), ("0.95", "0")],
)
def test_thirty_percent_beside_inps_up_to_the_whole(insurer: str, due: str) -> None:
    """INPS 0, 33, 66, 88 and 104.50: the last two leave 12 and nothing."""
    paid = _RULE.due(_MONDAY, Decimal(insurer), Decimal(110), _PAY)

    assert paid == Decimal(due)


def test_without_the_option_the_rate_is_a_target() -> None:
    """30 less the 33 of INPS: nothing."""
    target = _RULE.model_copy(update={"added_to_insurer": False})

    assert target.due(_MONDAY, _STANDARD, Decimal(110), _PAY) == 0


@pytest.mark.parametrize(
    ("day", "covered"),
    [(_MONDAY, True), (_TUESDAY, False), (date(2026, 3, 11), False)],
)
def test_the_sixth_birthday_ends_the_clause(day: date, *, covered: bool) -> None:
    """Born on 10 March 2020: the last day is 9 March 2026."""
    rule = present(rule_for_child(_RULE, _LEAVE))

    assert rule.valid_until == _TUESDAY
    assert rule.covers(day, _STANDARD, _STANDARD) is covered


def test_an_adopted_child_counts_from_the_entry_into_the_family() -> None:
    """Art. 36 D.Lgs. 151/2001: six years from the entry."""
    adopted = replace(_LEAVE, entered_family_on=date(2021, 5, 1))

    assert present(rule_for_child(_RULE, adopted)).valid_until == date(2027, 5, 1)


def test_a_rule_without_an_age_is_left_alone() -> None:
    """No clause, or one without a birthday."""
    plain = _RULE.model_copy(update={"child_age_years": None})

    assert rule_for_child(None, _LEAVE) is None
    assert rule_for_child(plain, _LEAVE) is plain


@pytest.mark.parametrize(
    ("start", "open_before", "stated"),
    [
        (_TUESDAY, True, False),
        (_TUESDAY, False, True),
        (_MONDAY, True, True),
        (None, True, True),
    ],
)
def test_an_earlier_clause_not_modelled_is_not_stated(
    start: date | None, *, open_before: bool, stated: bool
) -> None:
    """Only the days before ``valid_from`` with another clause."""
    rule = _RULE.model_copy(
        update={"valid_from": start, "earlier_clause_open": open_before}
    )

    assert (stated_rule(rule, _MONDAY) is rule) is stated
    assert stated_rule(None, _MONDAY) is None


def _integration(effect: EventEffect) -> tuple[Decimal, list[str]]:
    paid = [i.amount for i in effect.items if i.kind == "absence_integration_item"]
    return sum(paid, Decimal(0)), [
        i.code for i in effect.issues if i.code == "insured_absence_ccnl_not_modelled"
    ]


@pytest.mark.parametrize(
    ("update", "amount", "issues"),
    [
        ({}, "31.20", []),
        (
            {"valid_from": _TUESDAY, "earlier_clause_open": True},
            "0",
            ["insured_absence_ccnl_not_modelled"],
        ),
    ],
    ids=["paid", "earlier-clause"],
)
def test_the_days_of_a_leave(
    update: dict[str, object], amount: str, issues: list[str]
) -> None:
    """3,120 / 30 x 30% = 31.20 for the 9th; the 10th is the sixth birthday."""
    rules = InsuredAbsenceRules(parental=_RULE.model_copy(update=update))

    effect = _handle_parental_leave(_LEAVE, _clause_context(rules))

    assert _integration(effect) == (Decimal(amount), issues)


@pytest.mark.parametrize(
    ("update", "amount", "issues"),
    [
        ({}, "10.79", []),
        (
            {"valid_from": _TUESDAY, "earlier_clause_open": True},
            "0",
            ["insured_absence_ccnl_not_modelled"],
        ),
    ],
    ids=["paid", "earlier-clause"],
)
def test_the_half_days_of_a_leave_by_the_hour(
    update: dict[str, object], amount: str, issues: list[str]
) -> None:
    """C3, 2,158.26 / 30 x 30% / 2 = 10.79 for the half day of the 9th."""
    ctx = event_context(insured_request(3, category=WorkerCategory.IMPIEGATO))
    rules = InsuredAbsenceRules(parental=_RULE.model_copy(update=update))
    ctx = replace(ctx, insured=replace(present(ctx.insured), rules=rules))
    event = HourlyParentalLeaveEvent(
        (LeaveHours(_MONDAY, Decimal(4)), LeaveHours(_TUESDAY, Decimal(4))),
        date(2020, 3, 10),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
    )

    assert _integration(_handle_hourly_parental(event, ctx)) == (
        Decimal(amount),
        issues,
    )
