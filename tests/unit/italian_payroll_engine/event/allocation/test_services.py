"""The events a run rejects before any handler posts them (July 2026).

The checks run in processing order, so the first event of that order that
fails names the error.  Every date below is outside July unless stated.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.context.models import EffectiveDateContext
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation import services
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import event_hourly_terms
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.event.total.handlers import _EventAccumulator
    from italian_payroll_engine.sickness.day.models import SickPayRules

_JULY = EffectiveDateContext.from_period(2026, 7, date(2026, 7, 31))
_FIRST, _LAST = date(2026, 7, 1), date(2026, 7, 31)


def _ctx(*, shared: bool = False, counts: bool = False) -> _EventHandlerCtx:
    """Return a run context whose injury pool and visit rule are as stated.

    Only the fields the checks read are set; the handlers are never reached.

    Returns:
        The context with the injury pool and the visit rule given.
    """
    insured = SimpleNamespace(
        rules=SimpleNamespace(injury=SimpleNamespace(shared_comporto=shared))
    )
    cumulation = SimpleNamespace(
        medical_visit_hours_per_day=Decimal(6) if counts else None
    )
    rules = SimpleNamespace(ccnl=SimpleNamespace(cumulation=cumulation))
    sickness = SicknessTerms(
        employed=(_FIRST, _LAST), rules=cast("SickPayRules", rules)
    )
    return cast("_EventHandlerCtx", SimpleNamespace(insured=insured, sickness=sickness))


def _run(events: tuple[WorkEvent, ...], ctx: _EventHandlerCtx) -> None:
    """Run the checks of ``events`` in July; no handler is reached on a raise."""
    services._run_handlers(
        events,
        ctx,
        ("test", _JULY),
        cast("_EventAccumulator", None),
    )


def _parental(first: date, last: date) -> ParentalLeaveEvent:
    """Return a parental leave with no earlier leave taken.

    Returns:
        The leave from ``first`` to ``last``.
    """
    return ParentalLeaveEvent(
        first, last, date(2020, 1, 1), ParentalLeaveTaken(0, 0, 0)
    )


@pytest.mark.parametrize(
    ("shared", "index", "rejected"),
    [(True, 1, "WorkInjuryEvent"), (False, 0, "SicknessEpisode")],
)
def test_a_shared_pool_processes_the_injury_by_its_date_before_sickness(
    shared: bool, index: int, rejected: str
) -> None:
    """Injury 1 to 3 June and sickness 10 to 12 June, both before July.

    With a shared injury pool both are rank 0, so the earlier injury is
    checked first.  Without the pool the sickness is processed first.
    """
    sick = SicknessEpisode("sick", date(2026, 6, 10), date(2026, 6, 12))
    injury = WorkInjuryEvent(date(2026, 6, 1), date(2026, 6, 3))
    with pytest.raises(InvalidInputError, match=rf"event {index} \({rejected}\)"):
        _run((sick, injury), _ctx(shared=shared))


@pytest.mark.parametrize(
    ("counts", "index", "rejected"),
    [(True, 1, "MedicalVisitEvent"), (False, 0, "SicknessEpisode")],
)
def test_a_visit_counted_as_sickness_is_processed_by_its_date(
    counts: bool, index: int, rejected: str
) -> None:
    """A visit of 1 June, three hours, and sickness of 10 to 12 June.

    A counted visit (rank 0) sorts by date before the sickness, so it is
    checked first.  An uncounted visit keeps its place after the sickness.
    """
    sick = SicknessEpisode("sick", date(2026, 6, 10), date(2026, 6, 12))
    visit = MedicalVisitEvent(date(2026, 6, 1), hours=Decimal(3))
    with pytest.raises(InvalidInputError, match=rf"event {index} \({rejected}\)"):
        _run((sick, visit), _ctx(counts=counts))


def test_a_counted_visit_may_not_fall_on_a_day_of_sickness() -> None:
    """A three-hour visit and a sickness both on 10 July are an overlap.

    Under the converted model the visit counts as sickness, so it is rejected
    on the sick day.
    """
    sick = SicknessEpisode("sick", date(2026, 7, 10), date(2026, 7, 10))
    visit = MedicalVisitEvent(date(2026, 7, 10), hours=Decimal(3))
    with pytest.raises(InvalidInputError, match="overlaps another absence"):
        _run((sick, visit), _ctx(counts=True))


def test_a_leave_without_pay_may_not_share_a_day_with_sickness() -> None:
    """Sickness 10 to 11 July and a parental leave 11 to 12 July hold 11 July.

    A leave without employer pay and another suspension cannot hold one day.
    """
    sick = SicknessEpisode("sick", date(2026, 7, 10), date(2026, 7, 11))
    leave = _parental(date(2026, 7, 11), date(2026, 7, 12))
    with pytest.raises(InvalidInputError, match="both hold 2026-07-11"):
        _run((sick, leave), _ctx())


@pytest.mark.parametrize("hours", [Decimal(241), Decimal("240.01")])
def test_an_absence_over_240_hours_in_a_period_is_rejected(hours: Decimal) -> None:
    """An absence states more than 0 and at most 240 hours per period."""
    event = AbsenceEvent(date(2026, 7, 10), hours)
    with pytest.raises(InvalidInputError, match=r"<= 240 per period"):
        services._check_event_date(event, _JULY, 0)


def test_unpaid_absence_only_deducts_what_parental_leave_leaves_in_the_month() -> None:
    """A 27-day July paid by 26ths cannot deduct a 27th quota from cash."""
    leave = _parental(_FIRST, date(2026, 7, 15))
    absence = AbsenceEvent(
        date(2026, 7, 16),
        Decimal(14 * 8),
        end_date=_LAST,
        working_days=14,
        no_pay_due=True,
    )
    events = (absence, leave)
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 7),
        payment_date=_LAST,
        events=events,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(20), provincial_pay_element=False),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    handler = replace(
        event_context(
            ctx.cp,
            _LAST,
            ctx.resolver,
            ctx.policy_context,
            FringeThreshold(
                Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
            ),
        ),
        hourly=event_hourly_terms(ctx),
        insured=insured_terms(ctx),
        sickness=sickness_terms(ctx),
    )
    totals, _, entries = services._process_events(
        events, handler, ctx.run_id, ctx.contract.date_ctx
    )
    # Signed 28 March 2024 agreement, p. 65 and art. 215. The parental
    # leave consumes 13 of 26 quotas, each component rounded separately.
    chain = (Decimal("1257.46"), Decimal("524.22"), Decimal("2.07"))
    parental = sum(
        (component / 2).quantize(Decimal("0.01"), ROUND_HALF_UP) for component in chain
    )
    remainder = sum(chain) - parental
    assert [
        entry.amount
        for entry in entries
        if entry.account is AccountKind.EMPLOYEE_DEDUCTIONS
    ] == [parental, remainder]
    (decision,) = [row for row in totals.decisions if row.capability == "absence"]
    # The decision reports the signed gross effect, unlike the deduction ledger.
    assert decision.amount == -remainder
    assert decision.reason_code == "rest_of_month_without_pay"


def test_an_absence_of_240_hours_in_a_period_is_accepted() -> None:
    """240 hours is the limit itself, so it passes the check."""
    services._check_event_date(AbsenceEvent(date(2026, 7, 10), Decimal(240)), _JULY, 0)
