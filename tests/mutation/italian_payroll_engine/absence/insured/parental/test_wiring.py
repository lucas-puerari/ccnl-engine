"""Direct checks of parental leave facts and posting quantities."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.base.rules import LeaveBase
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    MaternityHoliday,
)
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.parental import handlers
from italian_payroll_engine.absence.insured.parental.holiday.rules import (
    parental_holiday_extra,
)
from italian_payroll_engine.absence.insured.parental.top_up.rules import ParentalTopUp
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.mutation.italian_payroll_engine.absence.insured import test_terms_of_the_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


@pytest.mark.parametrize("missing", [False, True])
def test_each_missing_parental_fact_has_its_own_issue(*, missing: bool) -> None:
    """The two incomplete facts are distinct from the provisional cohort."""
    issues = handlers._fact_issues(missing, missing, missing)
    expected = (
        (
            (
                "parental_top_up_history_unknown",
                "topped_up_days_before",
                CalculationStatus.INCOMPLETE,
            ),
            (
                "parental_sixth_month_end_unknown",
                "protection_ended_on",
                CalculationStatus.INCOMPLETE,
            ),
            (
                "parental_protection_end_unknown",
                "protection_ended_on",
                CalculationStatus.PROVISIONAL,
            ),
        )
        if missing
        else ()
    )
    assert tuple((i.code, i.fact, i.status) for i in issues) == expected
    assert all(
        i.capability == "parental_leave" and i.cause is IssueCause.FACT for i in issues
    )


@pytest.mark.parametrize(
    ("ordinary", "sixth_day", "expected"),
    [(None, False, 100), (70, True, 30), (100, True, 0)],
)
def test_holiday_preserves_the_larger_supplement_and_floors_at_zero(
    ordinary: int | None, *, sixth_day: bool, expected: int
) -> None:
    """The EUR 100 quota has zero statutory pay and a sixth-month target of EUR 60."""
    day = date(2026, 3, 2)
    record = RuleProvenance(status=ProvenanceStatus.MISSING)
    target = MaternityHoliday(rate=Decimal(1), provenance=record)
    sixth = MaternityRules(
        integration_rate=Decimal(1),
        integration_days=150,
        next_integration_rate=Decimal("0.60"),
        next_integration_days=30,
        parental_sixth_month=True,
        provenance=record,
    )
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
    )
    top_up = None if ordinary is None else Mock(spec=ParentalTopUp)
    if top_up is not None:
        assert ordinary is not None
        top_up.due.return_value = Decimal(ordinary)
    result = parental_holiday_extra(
        target,
        day,
        day,
        pay,
        Decimal(100),
        {day: Decimal(0)},
        [day] if top_up else [],
        top_up,
        [day] if sixth_day else [],
        sixth,
        frozenset({day}),
    )
    assert result == Decimal(expected)
    if top_up is not None:
        top_up.due.assert_called_once_with(day, Decimal(0), Decimal(100), pay)


@pytest.mark.parametrize("with_holiday", [False, True])
def test_parental_leave_passes_the_sunday_clause_to_the_posting_quantity(
    *, with_holiday: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One Sunday pays €30 INPS and a €70 holiday supplement for one unit."""
    terms = insured_terms(
        test_terms_of_the_run._context(ccnl_id="autorimesse-ic35", level_code="C4")
    )
    assert terms.rules is not None
    assert terms.pay is not None
    rule = terms.rules.parental
    assert rule is not None
    source = RuleProvenance(status=ProvenanceStatus.MISSING)
    holiday = MaternityHoliday(
        rate=Decimal(1), includes_sundays=True, provenance=source
    )
    maternity = MaternityRules(
        integration_rate=Decimal(1),
        integration_days=150,
        next_integration_rate=Decimal("0.60"),
        next_integration_days=30,
        parental_sixth_month=True,
        parental_holiday=holiday,
        provenance=source,
    )
    rules = (
        terms.rules.model_copy(update={"maternity": maternity})
        if with_holiday
        else None
    )
    pay = replace(
        terms.pay,
        chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        quota=replace(terms.pay.quota, divisor=Decimal(26), ordinary_days={}),
    )
    terms = replace(
        terms,
        pay=pay,
        employer=None,
        vertical=False,
        rules=rules,
        weekday_hours=(Decimal(8),) * 5 + (Decimal(0),) * 2,
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(insured=terms))
    day = date(2026, 11, 1)
    event = ParentalLeaveEvent(
        day,
        day,
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        protection_ended_on=date(2022, 9, 1),
    )
    extra = Mock(wraps=parental_holiday_extra)
    post = Mock(return_value=EventEffect())
    monkeypatch.setattr(
        handlers, "leave_base", Mock(return_value=LeaveBase(Decimal(100)))
    )
    monkeypatch.setattr(handlers, "parental_holiday_extra", extra)
    monkeypatch.setattr(handlers, "post_lines", post)

    result = handlers._handle_parental_leave(event, ctx)

    expected = (Decimal(70), Decimal(1)) if with_holiday else (Decimal(0), Decimal(0))
    assert result.decisions[0].inputs["indemnity"] == Decimal(30)
    assert post.call_args.args[0][-1] == (
        "intg",
        expected[0],
        "absence_integration_item",
        expected[1],
    )
    assert extra.call_args.args[6:10] == (
        [],
        rule if with_holiday else None,
        [],
        maternity if with_holiday else None,
    )
