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

from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.context.models import EffectiveDateContext
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation import services
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.events import (
    AbsenceEvent,
    FringeEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    NightShiftEvent,
    NursingRestEvent,
    OvertimeEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import (
    event_hourly_terms,
    stretch_terms,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.regime.models import EmployerActivity, EmploymentSector
from italian_payroll_engine.regime.nurse.rules import NurseOvertimeBasis, nurse_regime
from italian_payroll_engine.regime.requirement.rules import RegimeFacts
from italian_payroll_engine.regime.room.rules import SubstituteRoom
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.month.validators import (
    QUOTA_MISMATCH,
    WITH_UNPAID_ABSENCE,
)
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.event.total.handlers import _EventAccumulator
    from italian_payroll_engine.period.context.services import RunContext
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


def _july_context(
    events: tuple[WorkEvent, ...], *, change_day: int | None = None
) -> tuple[RunContext, _EventHandlerCtx]:
    full, half = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
    segments = (
        (
            MonthSegment(_FIRST, "4", full),
            MonthSegment(date(2026, 7, change_day), "4", half),
        )
        if change_day is not None
        else ()
    )
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 7),
        payment_date=_LAST,
        events=events,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(20), provincial_pay_element=False),
        full_time_weekly_hours=full,
        weekly_hours=half if change_day is not None else full,
        category=WorkerCategory.IMPIEGATO,
        month_segments=segments,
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
        stretched=stretch_terms(ctx),
    )
    return ctx, handler


def test_fringe_threshold_applies_to_the_combined_value_once() -> None:
    """EUR 600 and 500 cross the 1,000 threshold; a further 25 taxes only 25."""
    events = tuple(FringeEvent(_FIRST, Decimal(value)) for value in (600, 500, 25))
    ctx, handler = _july_context(events)

    totals, _, _ = services._process_events(events, handler, ctx.run_id, _JULY)

    assert totals.fringe_value == Decimal(1125)
    assert totals.fringe_inps == totals.fringe_irpef == Decimal(1125)


@pytest.mark.parametrize(("cap", "room"), [(60, 200), (1500, 60)])
def test_night_events_share_the_remaining_substitute_tax_capacity(
    cap: int, room: int
) -> None:
    """Two EUR 40 premiums draw EUR 40 then EUR 20 from the limiting EUR 60."""
    events = tuple(
        NightShiftEvent(day, supplement_amount=Decimal(40)) for day in (_FIRST, _LAST)
    )
    ctx, handler = _july_context(events)
    handler = replace(
        handler,
        work_time_regime=load_variable_pay_rules(2026).notte_festivi_turni,
        worker_facts=RegimeFacts(
            prior_income=Decimal(20000),
            sector=EmploymentSector.PRIVATE,
            activity=EmployerActivity.OTHER,
        ),
        work_time_cap=RegimeCapAccount(used=Decimal(1500 - cap)),
        substitute_room=SubstituteRoom(Decimal(0), Decimal(0), Decimal(room)),
    )

    totals, _, _ = services._process_events(events, handler, ctx.run_id, _JULY)

    assert totals.work_time_cap_used == Decimal(60)


def test_hourly_parental_leave_cannot_share_a_nursing_rest_day() -> None:
    """The CCNL's general hourly criterion forbids claiming both on one day."""
    born = date(2026, 1, 1)
    events = (
        HourlyParentalLeaveEvent(
            (LeaveHours(_FIRST, Decimal(4)),),
            born,
            ParentalLeaveTaken(0, 0, 0),
            Decimal(8),
            protection_ended_on=date(2026, 4, 1),
            local_hourly_agreement=False,
        ),
        NursingRestEvent((LeaveHours(_FIRST, Decimal(2)),), born),
    )
    ctx, handler = _july_context(events)
    clause = ParentalHourlyClause(
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING)
    )
    handler = replace(
        handler, insured=replace(present(handler.insured), hourly_clause=clause)
    )

    with pytest.raises(InvalidInputError) as caught:
        services._process_events(events, handler, ctx.run_id, _JULY)

    assert caught.value.field == "HourlyParentalLeaveEvent.hours"
    assert str(caught.value) == (
        "HourlyParentalLeaveEvent.hours: the leave by the hour cannot fall on a day "
        "of nursing rest (2026-07-01): art. 32 c. 1-ter D.Lgs. 151/2001"
    )


def test_sickness_across_a_change_keeps_one_certificate_and_two_dated_postings() -> (
    None
):
    """A certificate spanning the change is posted on each side, then closed once."""
    event = SicknessEpisode("split", date(2026, 7, 14), date(2026, 7, 17))
    events = (FringeEvent(_FIRST, Decimal(1)), event)
    ctx, handler = _july_context(events, change_day=16)

    totals, _, entries = services._process_events(events, handler, ctx.run_id, _JULY)

    assert totals.sickness_episodes == (replace(event, certified_until=event.ended_on),)
    deductions = [
        e.entry_id for e in entries if e.account is AccountKind.EMPLOYEE_DEDUCTIONS
    ]
    assert len(deductions) == 2
    assert all(f"{ctx.run_id}_evt1" in entry for entry in deductions)
    assert "_from_16" not in deductions[0]
    assert "_from_16" in deductions[1]


def test_a_calendar_only_sick_day_keeps_the_rounding_of_the_previous_stretch() -> None:
    """The 18 and 19 July advances are 50% of the clerk's daily INPS base.

    With two extra months, (1,800 + (2 * 1,800 + 3.60) / 12) / 30 is 70.01.
    Sunday has no monthly pay unit. Round the two advances together, booking
    35.01 Saturday and the remaining 35.00 Sunday.
    """
    event = SicknessEpisode(
        "split",
        date(2026, 7, 15),
        date(2026, 7, 19),
        inps_base=InpsSicknessBase(Decimal(1800), Decimal("3.60")),
    )
    events = (event,)
    ctx, handler = _july_context(events, change_day=19)

    _, _, entries = services._process_events(events, handler, ctx.run_id, _JULY)

    assert [entry.amount for entry in entries if entry.entry_id.endswith("_inps")] == [
        Decimal("35.01"),
        Decimal("35.00"),
    ]


def test_last_unpaid_day_and_sickness_fill_the_same_monthly_quota() -> None:
    """The July sick days take 26 quotas; the last day is unpaid, not worked."""
    sick = SicknessEpisode("sick", _FIRST, date(2026, 7, 30))
    absence = AbsenceEvent(_LAST, Decimal(8), working_days=1, no_pay_due=True)
    events = (absence, sick)
    ctx, handler = _july_context(events)

    totals, _, _ = services._process_events(events, handler, ctx.run_id, _JULY)

    assert {issue.code for issue in totals.issues}.isdisjoint({
        QUOTA_MISMATCH,
        WITH_UNPAID_ABSENCE,
    })


def test_a_relapse_in_the_same_month_continues_the_already_posted_episode() -> None:
    """Three waiting days on the first certificate exhaust the INPS waiting period."""
    first = SicknessEpisode("first", _FIRST, date(2026, 7, 3))
    relapse = SicknessEpisode("relapse", date(2026, 7, 10), date(2026, 7, 10), "first")
    events = (relapse, first)
    ctx, handler = _july_context(events)

    totals, _, entries = services._process_events(events, handler, ctx.run_id, _JULY)

    assert totals.sickness_episodes == (
        replace(first, certified_until=first.ended_on),
        replace(relapse, certified_until=relapse.ended_on),
    )
    assert [
        entry.entry_id for entry in entries if entry.entry_id.endswith("_inps")
    ] == [f"cash_{ctx.run_id}_evt0_inps"]


def test_nurse_overtime_rounds_tax_on_the_cumulative_net() -> None:
    """At 10% contributions, 10.05 and 12.12 net to 9.04 and 10.91.

    The two tax postings are 0.45 and 0.55 minus 0.45 at the SSN's 5% rate.
    """
    events = tuple(
        OvertimeEvent(day, Decimal(1), hourly_rate=Decimal(rate), multiplier=Decimal(1))
        for day, rate in [(_FIRST, "10.05"), (_LAST, "2.07")]
    )
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 7),
        payment_date=_LAST,
        events=events,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        employer=EmployerProfile(headcount=Headcount(20)),
        roles=frozenset({"infermiere"}),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    regime, facts = nurse_regime(
        ctx.contract.ccnl.parameters,
        load_variable_pay_rules(2026).nurse_overtime,
        request,
        RegimeFacts(sector=EmploymentSector.PUBLIC),
    )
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
        worker_facts=facts,
        nurse_overtime_regime=regime,
        nurse_overtime_basis=NurseOvertimeBasis(rate=Decimal("0.10")),
    )

    totals, _, entries = services._process_events(events, handler, ctx.run_id, _JULY)

    assert totals.nurse_overtime_gross == Decimal("12.12")
    assert totals.nurse_overtime_taxed == Decimal("10.91")
    assert [e.amount for e in entries if e.account is AccountKind.SUBSTITUTE_TAX] == [
        Decimal("0.45"),
        Decimal("0.10"),
    ]
