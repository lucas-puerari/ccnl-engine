"""The leave of a CCNL that adds months, and the pay before a leave INPS pays.

Acconciatura level 3, hired in January 2020: 1,472.00 of minimo and 23.25 of
increments, 1,495.25 a month, 173 hours; art. 61 bis pays 30% of the minimo for two
months.  Commercio art. 17 adds ninety days.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.base.rules import LeaveBase
from italian_payroll_engine.absence.insured.days.rules import (
    deducted_days,
    month_of_leave,
)
from italian_payroll_engine.absence.insured.handlers import _decision
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.violence import handlers
from italian_payroll_engine.absence.insured.violence.handlers import (
    _clause_pay,
)
from italian_payroll_engine.absence.insured.violence.rules import DayShare
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.absence.rules import AbsenceTerms
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.events import GenderViolenceLeaveEvent, LeaveHours
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ID = "acconciatura-estetica-confartigianato"


def _run(event: GenderViolenceLeaveEvent, ccnl_id: str, month: int) -> PeriodResult:
    level, category = (
        ("3", WorkerCategory.OPERAIO)
        if ccnl_id == _ID
        else ("4", WorkerCategory.IMPIEGATO)
    )
    return commercio_run(
        event, ccnl_id=ccnl_id, month=month, level_code=level, category=category
    )


def _days(first: date, last: date) -> tuple[date, ...]:
    span = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return tuple(day for day in span if day.weekday() <= 4)


def _posted(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def test_a_month_with_a_day_by_the_hour_is_its_hours() -> None:
    """20 days of 8 hours, 160 / 173 of the month, and 4 hours of 31 August.

    Deducted 1,382.89 and 34.57; paid 30% of 164 hours of 1,472.00 / 173, 418.63.
    """
    leave = GenderViolenceLeaveEvent(
        days=_days(date(2026, 8, 3), date(2026, 8, 28)),
        hours=(LeaveHours(date(2026, 8, 31), Decimal(4)),),
        days_taken_before=Decimal(90),
    )
    posted = _posted(_run(leave, _ID, 8))

    assert sorted(posted.values()) == [
        Decimal("34.57"),
        Decimal("418.63"),
        Decimal("1382.89"),
    ]


def test_a_month_inps_pays_is_its_days() -> None:
    """21 days of 8 hours of August, 168 / 173, and nothing of the firm.

    1,429.46 of the minimo and 22.58 of the increments.
    """
    leave = GenderViolenceLeaveEvent(days=_days(date(2026, 8, 3), date(2026, 8, 31)))
    posted = _posted(_run(leave, _ID, 8))

    assert posted["abs"] == Decimal("1452.04")
    assert "own" not in posted


@pytest.mark.parametrize(("minimum", "expected"), [(False, "45"), (True, "50")])
def test_a_closing_deduction_only_adjusts_the_ordinary_employer_target(
    minimum: bool, expected: str
) -> None:
    """Half of a EUR 100 quota is EUR 50; half of the EUR 10 cap is EUR 5."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.gender_violence
    assert rules is not None
    day, next_day = date(2026, 8, 3), date(2026, 8, 4)
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
    )
    assert _clause_pay(
        (
            DayShare(day, False, Decimal("0.5"), Decimal("0.5")),
            DayShare(next_day, True, Decimal("0.5"), Decimal(0)),
        ),
        GenderViolenceLeaveEvent((day,)),
        pay,
        rules.model_copy(update={"of_minimum": minimum}),
        HourlyTerms(),
        Decimal(173),
        adjustment=Decimal(-10),
    ) == Decimal(expected)


@pytest.mark.parametrize("ccnl_id", [_ID, "commercio-confcommercio"])
@pytest.mark.parametrize(("before", "asked"), [("89", True), ("90", False)])
def test_the_pay_before_is_asked_for_a_day_of_inps(
    ccnl_id: str, before: str, asked: bool
) -> None:
    """The base of the indemnity: without an INPS day the base is not read."""
    leave = GenderViolenceLeaveEvent(
        days=_days(date(2026, 3, 2), date(2026, 3, 6)),
        days_taken_before=Decimal(before),
    )
    result = _run(leave, ccnl_id, 3)
    named = {b.detail.split("/")[-1] for b in result.blockers}

    assert ("violence_base_pay" in named) is asked


def test_measure_keeps_monthly_leave_distinct_from_statutory_days() -> None:
    """With no statutory days, a clause measured in months takes the month."""
    rules = present(
        present(present(load_ccnl(_ID).work_rules).insured_absence).gender_violence
    )
    day = DayShare(date(2026, 3, 5), False, Decimal(0), Decimal(1))
    assert handlers._measure((day,), None) is deducted_days
    assert handlers._measure((day,), rules) is month_of_leave


def test_employer_pay_adds_piecework_and_hourly_pay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """EUR 50 half-day pay, EUR 6 + 8 piecework and EUR 40 hours make EUR 104."""
    first, last = date(2026, 3, 5), date(2026, 3, 6)
    hours = (LeaveHours(last, Decimal(4)),)
    event = GenderViolenceLeaveEvent((first,), hours)
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
        piecework={first: Decimal(12), last: Decimal(8)},
    )
    shares = (
        DayShare(first, False, Decimal("0.5"), Decimal("0.5")),
        DayShare(last, True, Decimal(0), Decimal("0.5")),
    )
    valuation = Mock(wraps=deducted_days)
    hourly_pay = Mock(return_value=Decimal(40))
    monkeypatch.setattr(handlers, "hours_pay", hourly_pay)
    hourly = HourlyTerms()
    assert handlers._employer_pay(shares, event, pay, valuation, hourly) == Decimal(104)
    valuation.assert_not_called()
    hourly_pay.assert_called_once_with(
        hours,
        (last, last),
        hourly,
        "gender_violence_leave",
        handlers.VIOLENCE_HOURS_UNDERIVED,
    )


@pytest.mark.parametrize(("accrues", "tfr"), [(True, "85.80"), (False, "-50.20")])
def test_handler_keeps_cash_and_tfr_components_separate(
    monkeypatch: pytest.MonkeyPatch, *, accrues: bool, tfr: str
) -> None:
    """EUR 46 employer pay and EUR 15.40 diaria; only qualifying pay accrues TFR."""
    ctx = context()
    terms = present(ctx.insured)
    rules = present(present(load_ccnl(_ID).work_rules).insured_absence)
    clause = present(rules.gender_violence).model_copy(
        update={
            "of_minimum": False,
            "employer_rate": Decimal("0.5"),
            "no_accrual": not accrues,
        }
    )
    first, last = date(2026, 3, 5), date(2026, 3, 6)
    hours = (LeaveHours(first, Decimal(4)),)
    event = GenderViolenceLeaveEvent((last,), hours, days_taken_before=Decimal("89.5"))
    school = load_ccnl("istruzione-ricerca-aran")
    allowance = next(a for level in school.levels for a in level.fixed_allowances)
    excluded = allowance.model_copy(
        update={"tfr_relevant": False, "absence_relevant": True}
    )
    pay = MonthPay(
        MonthlyPayChain(Decimal(2080), Decimal(0), ((excluded, Decimal(520)),)),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
        agreed_share=Decimal(260),
        tfr_share=Decimal(520),
        piecework={first: Decimal(7), last: Decimal(12)},
        room=Decimal(80),
    )
    absence = Mock(spec=AbsenceTerms)
    insured = replace(
        terms,
        absence=absence,
        pay=pay,
        rules=rules.model_copy(update={"gender_violence": clause}),
        hourly_divisor=Decimal(200),
        part_time=Decimal("0.5"),
    )
    base = Mock(return_value=LeaveBase(Decimal(150)))
    absent = Mock(return_value=Decimal(24))
    post = Mock(return_value=EventEffect(tfr_delta=Decimal(2)))
    decide = Mock(wraps=_decision)
    measure = Mock(wraps=handlers._measure)
    monkeypatch.setattr(handlers, "_measure", measure)
    monkeypatch.setattr(handlers, "leave_base", base)
    monkeypatch.setattr(handlers, "hours_pay", Mock(return_value=Decimal(40)))
    monkeypatch.setattr(handlers, "suspended_pay", absent)
    monkeypatch.setattr(handlers, "post_lines", post)
    monkeypatch.setattr(handlers, "_decision", decide)
    effect = handlers._handle_gender_violence_leave(
        event, replace(ctx, insured=insured)
    )
    absent.assert_called_once_with(absence, (last,), Decimal(4))
    assert measure.call_count == (2 if accrues else 3)
    assert all(call.args[1] is clause for call in measure.call_args_list)
    assert (
        base.call_args.kwargs["field"] == "GenderViolenceLeaveEvent.violence_base_pay"
    )
    assert base.call_args.kwargs["capability"] == "gender_violence_leave"
    assert effect.tfr_delta == Decimal(tfr)
    result = decide.call_args.args[3]
    assert (result.units, result.days, result.deduction) == (
        Decimal(5),
        2,
        Decimal(120),
    )
    assert (result.indemnity, result.integration) == (Decimal(75), Decimal("61.40"))


def test_without_an_agreement_rule_the_handler_still_pays_inps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """One statutory day at a EUR 150 base has no employer top-up."""
    ctx = context()
    terms = replace(present(ctx.insured), rules=None)
    monkeypatch.setattr(
        handlers, "leave_base", Mock(return_value=LeaveBase(Decimal(150)))
    )
    event = GenderViolenceLeaveEvent((date(2026, 3, 5),))
    effect = handlers._handle_gender_violence_leave(event, replace(ctx, insured=terms))
    (decision,) = effect.decisions
    assert decision.inputs["indemnity"] == Decimal(150)
    assert decision.inputs["integration"] == Decimal(0)


def test_a_leave_outside_the_run_names_its_capability() -> None:
    """An April leave cannot be sent to a March calculation."""
    with pytest.raises(InvalidInputError) as rejected:
        handlers._handle_gender_violence_leave(
            GenderViolenceLeaveEvent((date(2026, 4, 1),)), context()
        )
    assert rejected.value.feature == "gender_violence_leave"
