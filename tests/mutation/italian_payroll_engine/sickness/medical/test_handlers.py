"""The medical-visit bank and the distinction between an hour and a whole day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.events import (
    AbsenceEvent,
    MedicalVisitEvent,
    SicknessEpisode,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.medical import handlers
from italian_payroll_engine.sickness.medical.validators import (
    check_medical_visit_overlap,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 2)


def _run(
    event: MedicalVisitEvent, *, ccnl: str = "enti-ricerca-aran", level: str = "III"
) -> PeriodResult:
    """Return the computed visit of the selected level.

    Returns:
        The payroll result for the visit.
    """
    return commercio_run(event, ccnl_id=ccnl, level_code=level)


def test_exact_bank_limit_and_one_hour_past_it() -> None:
    """12 + 6 = 18 is covered; 13 + 6 = 19 has no known paid leave."""
    covered = _run(
        MedicalVisitEvent(_DAY, used_hours=Decimal(12), daily_hours=Decimal(6))
    )
    exceeded = _run(
        MedicalVisitEvent(_DAY, used_hours=Decimal(13), daily_hours=Decimal(6))
    )
    assert covered.unpaid_absence_deduction == Decimal("108.17")
    assert exceeded.unpaid_absence_deduction == 0
    assert "medical_visit_hours_exceeded" in {i.code for i in exceeded.issues}
    assert exceeded.period_gross - exceeded.unpaid_absence_deduction == Decimal(
        "3245.41"
    )


def test_unknown_bank_hours_notice_keeps_certain_pay() -> None:
    """A protected hour has no deduction even without the historical balance."""
    result = _run(MedicalVisitEvent(_DAY, hours=Decimal(2)))
    assert result.unpaid_absence_deduction == 0
    assert "medical_visit_hours_unstated" in {i.code for i in result.issues}
    assert result.period_gross == Decimal("3245.41")
    day = _run(MedicalVisitEvent(_DAY))
    assert day.unpaid_absence_deduction == Decimal("108.17")
    (issue,) = (i for i in day.issues if i.code == "medical_visit_hours_unstated")
    assert (issue.capability, issue.blocks, issue.status) == (
        "sickness",
        False,
        CalculationStatus.PROVISIONAL,
    )


def test_full_day_cannot_be_deducted_twice() -> None:
    """One medical day is not an unpaid absence or a second sick day."""
    day = MedicalVisitEvent(_DAY, used_hours=Decimal(0), daily_hours=Decimal(6))
    hourly = MedicalVisitEvent(_DAY, hours=Decimal(2))
    unpaid = AbsenceEvent(
        _DAY,
        Decimal(6),
        hourly_rate=Decimal(10),
        suspends_accrual=False,
        no_pay_due=False,
    )
    episode = SicknessEpisode("overlap", _DAY, _DAY)
    check_medical_visit_overlap((day,))
    check_medical_visit_overlap((hourly, episode))
    earlier_hour = MedicalVisitEvent(date(2026, 3, 1), hours=Decimal(2))
    for other in (day, hourly, unpaid, episode):
        with pytest.raises(InvalidInputError) as raised:
            check_medical_visit_overlap((earlier_hour, day, other))
        assert (raised.value.code, raised.value.field) == (
            "invalid_input",
            "MedicalVisitEvent.event_date",
        )


def test_ineligible_level_and_agreement_dont_gain_visit_pay() -> None:
    """An absent rule and a level outside its scope cannot assert paid leave."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(2), used_hours=Decimal(0))
    for agreement, level in (
        ("istruzione-ricerca-aran", "DOCENTE_SECONDARIA"),
        ("afam-aran", "DOCENTE_PRIMA_FASCIA"),
        ("commercio-confcommercio", "4"),
    ):
        result = _run(event, ccnl=agreement, level=level)
        (issue,) = (
            i for i in result.issues if i.code == "medical_visit_rule_unavailable"
        )
        assert (issue.capability, issue.status) == (
            "sickness",
            CalculationStatus.INCOMPLETE,
        )
        assert result.unpaid_absence_deduction == 0


@pytest.mark.parametrize("daily", [True, False])
def test_visit_decision_preserves_day_bank_provenance_and_deduction(
    monkeypatch: pytest.MonkeyPatch, daily: bool
) -> None:
    """12 previously used plus 6 requested exactly reaches the 18-hour cap."""
    ccnl = load_ccnl("enti-ricerca-aran")
    clause = present(present(ccnl.work_rules).sickness_rules)
    rules = SickPayRules(load_sick_pay_rates(), True, clause)
    ctx = cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            sickness=SicknessTerms(rules=rules),
            hourly=SimpleNamespace(
                level_code="III", ruleset="ccnl/fixture", version="1"
            ),
            fixed_term_leave=None,
        ),
    )
    event = MedicalVisitEvent(
        _DAY,
        used_hours=Decimal(12),
        **{"daily_hours" if daily else "hours": Decimal(6)},
    )
    deduction = PostingIntent(
        "deduction_fixture",
        "fixture",
        "absence_deduction",
        AccountKind.EMPLOYEE_DEDUCTIONS,
        Decimal(15),
    )
    handle_day = Mock(return_value=EventEffect())
    handle_hours = Mock(return_value=EventEffect(intents=[deduction]))
    monkeypatch.setattr(handlers, "counts_appointments", Mock(return_value=True))
    monkeypatch.setattr(handlers, "_handle_sickness_episode", handle_day)
    monkeypatch.setattr(handlers, "hourly_visit_effect", handle_hours)
    limit_issues = Mock(wraps=handlers._limit_issues)
    monkeypatch.setattr(handlers, "_limit_issues", limit_issues)
    effect = handlers.handle_medical_visit(event, ctx)
    assert effect.issues == []
    (decision,) = effect.decisions
    source = present(present(clause.medical_visit_provenance).location)
    assert (decision.capability, decision.status, decision.source) == (
        "sickness",
        CalculationStatus.FINAL,
        source,
    )
    if daily:
        handle_day.assert_called_once_with(
            SicknessEpisode("visit_2026-03-02", _DAY, _DAY), ctx
        )
        handle_hours.assert_not_called()
        assert (decision.reason_code, decision.amount) == ("medical_visit_daily", None)
    else:
        handle_hours.assert_called_once_with(event, ctx, rules)
        handle_day.assert_not_called()
        assert (decision.reason_code, decision.amount) == (
            "medical_visit_hourly",
            Decimal(15),
        )
    assert decision.inputs == {
        "day": "2026-03-02",
        "hours": Decimal(0 if daily else 6),
        "hours_limit": Decimal(18),
    }
    limit_issues.assert_called_once_with(event, Decimal(18), source.section)


@pytest.mark.parametrize("rule_state", ["absent", "no_limit", "no_provenance"])
def test_a_missing_visit_clause_never_prices_leave(rule_state: str) -> None:
    """Every missing part of the authority for leave blocks pricing."""
    clause = present(present(load_ccnl("enti-ricerca-aran").work_rules).sickness_rules)
    if rule_state == "no_limit":
        clause = clause.model_copy(update={"medical_visit_hours_limit": None})
    elif rule_state == "no_provenance":
        clause = clause.model_copy(update={"medical_visit_provenance": None})
    rules = (
        None
        if rule_state == "absent"
        else SickPayRules(load_sick_pay_rates(), True, clause)
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(sickness=SicknessTerms(rules=rules)))
    effect = handlers.handle_medical_visit(
        MedicalVisitEvent(_DAY, hours=Decimal(2)), ctx
    )
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.status) == (
        "medical_visit_rule_unavailable",
        "sickness",
        CalculationStatus.INCOMPLETE,
    )
    assert not effect.items
