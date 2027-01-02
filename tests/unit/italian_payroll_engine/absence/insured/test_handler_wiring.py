"""Direct checks of the data passed between insured absence stages."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import partial
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured import handlers
from italian_payroll_engine.absence.insured.base.rules import LeaveBase
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.permit import handlers as permit_handlers
from italian_payroll_engine.absence.insured.rest import handlers as rest_handlers
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    LeaveHours,
    MaternityLeaveEvent,
    NursingRestEvent,
    SicknessEpisode,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured import test_terms_of_the_run
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    event_context,
    insured_request,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.compensation.hourly.absence.rules import AbsenceTerms
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def test_work_injury_keeps_the_dated_terms_history_and_suspension(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The injury begins in October; November's two units add €20 to €5 TFR."""
    run = test_terms_of_the_run._context()
    terms = insured_terms(run)
    clause = present(present(terms.rules).injury)
    pay = present(terms.pay)
    pay = replace(
        pay,
        quota=replace(pay.quota, divisor=Decimal(26), week_assumed=True),
        agreed_share=Decimal(40),
        tfr_share=Decimal(260),
    )
    terms = replace(terms, pay=pay, shift_average=Decimal(60))
    sickness = sickness_terms(run)
    ctx = cast("_EventHandlerCtx", SimpleNamespace(insured=terms, sickness=sickness))
    on = date(2026, 10, 28)
    span = (date(2026, 11, 1), date(2026, 11, 3))
    event = WorkInjuryEvent(on, span[1])
    history = SicknessEpisode("injury", on, span[1])
    selected = Mock(return_value=clause)
    comporto = Mock(return_value=(clause, history, ()))
    payer = Mock(return_value=(clause, ()))
    wage = Mock(return_value=(clause, ()))
    shared = Mock(return_value=clause)
    historical = Mock(return_value=(clause, ()))
    paid = Mock(return_value=span)
    notice = Mock(return_value=())
    advance = Mock(return_value=False)
    for name, spy in {
        "worker_rules": selected,
        "injury_comporto": comporto,
        "injury_payer": payer,
        "on_february_wage": wage,
        "shared_injury_rules": shared,
        "on_prior_net_pay": historical,
        "paid_span": paid,
        "disease_notice": notice,
        "employer_advances": advance,
    }.items():
        monkeypatch.setattr(handlers, name, spy)
    monkeypatch.setattr(
        handlers,
        "injury_month",
        Mock(return_value=InsuredPay(Decimal(2), Decimal(200), Decimal(120), 2)),
    )
    monkeypatch.setattr(handlers, "with_injury_ratei", Mock())
    monkeypatch.setattr(
        handlers, "post_lines", Mock(return_value=EventEffect(tfr_delta=Decimal(5)))
    )

    result = handlers._handle_work_injury(event, ctx)

    selected.assert_called_once_with(clause, terms, on, 0)
    comporto.assert_called_once_with(clause, event, span, sickness, 3)
    payer.assert_called_once_with(clause, terms.employer)
    wage.assert_called_once_with(clause, terms, event, 2026)
    shared.assert_called_once_with(clause, sickness, on, span, 3)
    historical.assert_called_once_with(
        clause, replace(pay, agreed_share=Decimal(100)), event
    )
    paid.assert_called_once_with(clause, event, span)
    notice.assert_called_once_with(clause, event, span[1])
    advance.assert_called_once_with(clause, terms, on)
    assert result.sickness_episode is history
    assert result.tfr_delta == Decimal(25)
    assert any(
        issue.code == "workplace_injury_week_days_assumed"
        and issue.capability == "workplace_injury"
        and not issue.blocks
        for issue in result.issues
    )


@pytest.mark.parametrize(
    ("capability", "ordinary_day", "reported"),
    [
        ("parental_leave", 2, True),
        ("extraordinary_leave", 3, True),
        ("extraordinary_leave", 4, False),
        ("paternity_leave", 2, False),
    ],
)
def test_ordinary_deduction_reading_depends_on_capability_and_inclusive_span(
    capability: str, ordinary_day: int, reported: bool
) -> None:
    """The reading includes both boundary dates for covered capabilities."""
    terms = insured_terms(test_terms_of_the_run._context())
    assert terms.pay is not None
    day = date(2026, 11, ordinary_day)
    quota = replace(terms.pay.quota, ordinary_days={day: (day,)})
    terms = replace(terms, pay=replace(terms.pay, quota=quota))
    pay = InsuredPay(Decimal(1), Decimal(100), Decimal(80), 1)

    result = handlers._decision(
        capability,
        terms,
        (date(2026, 11, 2), date(2026, 11, 3)),
        pay,
        modelled=True,
        advanced=True,
    )

    assert ("ordinary_deduction_reading" in result.inputs) is reported
    assert result.amount == Decimal(80)


def test_maternity_adds_shift_pay_and_preserves_existing_tfr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two €100 days plus €7.69 in extras, less €160 INPS, give €47.69."""
    terms = insured_terms(test_terms_of_the_run._context())
    assert terms.rules is not None
    assert terms.pay is not None
    maternity = MaternityRules(
        integration_rate=Decimal(1),
        integration_days=150,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    pay = replace(
        terms.pay,
        chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        agreed_share=Decimal(40),
    )
    absence = cast("AbsenceTerms", SimpleNamespace())
    terms = replace(
        terms,
        pay=pay,
        shift_average=Decimal(60),
        rules=terms.rules.model_copy(update={"maternity": maternity}),
        absence=absence,
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(insured=terms))
    first, last = date(2026, 11, 2), date(2026, 11, 3)
    event = MaternityLeaveEvent(first, last)
    post_absence = Mock()
    suspended = Mock(return_value=Decimal(20))
    monkeypatch.setattr(
        handlers, "leave_base", Mock(return_value=LeaveBase(Decimal(100)))
    )
    monkeypatch.setattr(
        handlers, "post_lines", Mock(return_value=EventEffect(tfr_delta=Decimal(5)))
    )
    monkeypatch.setattr(handlers, "post_absence", post_absence)
    monkeypatch.setattr(handlers, "suspension_tfr", suspended)

    result = handlers._handle_maternity_leave(event, ctx)

    assert result.decisions[0].inputs["integration"] == Decimal("47.69")
    post_absence.assert_called_once_with(
        result, absence, "maternity", ((first, 0), (last, 1)), None, ctx
    )
    assert suspended.call_args.args[:2] == (terms, Decimal(2))
    assert tuple(suspended.call_args.args[2]) == (first, last)
    assert result.tfr_delta == Decimal(25)


@pytest.mark.parametrize("in_month", [False, True])
def test_nursing_rest_records_hours_and_only_its_in_month_days(
    *, in_month: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Three hours in November at €10 each are paid in full for two days."""
    terms = insured_terms(test_terms_of_the_run._context())
    if not in_month:
        terms = replace(terms, employed=(date(2026, 12, 1), date(2026, 12, 31)))
    ctx = cast("_EventHandlerCtx", SimpleNamespace(insured=terms, hourly=None))
    pieces = (
        LeaveHours(date(2026, 10, 30), Decimal(1)),
        LeaveHours(date(2026, 11, 2), Decimal(2)),
        LeaveHours(date(2026, 11, 3), Decimal(1)),
    )
    event = NursingRestEvent(pieces, date(2026, 8, 1))
    if not in_month:
        with pytest.raises(InvalidInputError) as error:
            rest_handlers._handle_nursing_rest(event, ctx)
        assert (error.value.feature, error.value.field) == (
            "nursing_rests",
            "NursingRestEvent",
        )
        return
    decision = Mock(wraps=handlers._decision)
    monkeypatch.setattr(rest_handlers, "_decision", decision)
    monkeypatch.setattr(rest_handlers, "hours_pay", Mock(return_value=Decimal(30)))
    monkeypatch.setattr(rest_handlers, "post_lines", Mock(return_value=EventEffect()))

    result = rest_handlers._handle_nursing_rest(event, ctx)

    assert decision.call_args.args[3] == InsuredPay(
        Decimal(3), Decimal(30), Decimal(30), 2
    )
    assert result.decisions[0].amount == Decimal(30)


def test_disability_permit_keeps_daily_units_separate_from_hourly_pay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """One €100 daily quota and two €10 hours are repaid in full."""
    terms = insured_terms(test_terms_of_the_run._context())
    pay = replace(
        present(terms.pay),
        chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
    )
    ctx = cast(
        "_EventHandlerCtx",
        SimpleNamespace(insured=replace(terms, pay=pay), hourly=None),
    )
    event = DisabilityPermitEvent(
        (date(2026, 11, 2),), hours=(LeaveHours(date(2026, 11, 3), Decimal(2)),)
    )
    decision = Mock(wraps=handlers._decision)
    monkeypatch.setattr(permit_handlers, "_decision", decision)
    monkeypatch.setattr(permit_handlers, "hours_pay", Mock(return_value=Decimal(20)))
    monkeypatch.setattr(permit_handlers, "post_lines", Mock(return_value=EventEffect()))

    result = permit_handlers._handle_disability_permit(event, ctx)

    assert decision.call_args.args[3] == InsuredPay(
        Decimal(1), Decimal(120), Decimal(120), 1
    )
    assert result.decisions[0].amount == Decimal(120)


@pytest.mark.parametrize(
    ("event", "feature", "field"),
    [
        (None, "maternity_leave", "MaternityLeaveEvent"),
        (
            MaternityLeaveEvent(date(2026, 4, 1), date(2026, 4, 1)),
            "maternity_leave",
            "MaternityLeaveEvent",
        ),
        (
            WorkInjuryEvent(date(2026, 4, 1), date(2026, 4, 1)),
            "workplace_injury",
            "WorkInjuryEvent",
        ),
    ],
    ids=["no-terms", "maternity-outside-month", "injury-outside-month"],
)
def test_span_without_insured_terms_rejects_the_event(
    event: MaternityLeaveEvent | WorkInjuryEvent | None,
    feature: str,
    field: str,
) -> None:
    """An event cannot pay on a run without any insured terms or overlapping days."""
    day = date(2026, 11, 2)
    if event is None:
        reject: Callable[[], object] = partial(
            handlers._span, MaternityLeaveEvent(day, day), None, "maternity_leave"
        )
    elif isinstance(event, MaternityLeaveEvent):
        reject = partial(
            handlers._handle_maternity_leave, event, event_context(insured_request(3))
        )
    else:
        reject = partial(
            handlers._handle_work_injury, event, event_context(insured_request(3))
        )
    with pytest.raises(InvalidInputError) as error:
        reject()
    assert (error.value.feature, error.value.field) == (feature, field)
