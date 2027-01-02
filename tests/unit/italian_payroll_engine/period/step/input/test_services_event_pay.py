"""Variable-event inputs that determine pay and its treatment in March 2026."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    ArrearsEvent,
    BilateralFundEvent,
    BonusEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    PaternityLeaveEvent,
    PresenceWorkEvent,
    SicknessEpisode,
    StandbyEvent,
    StandbyKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmployerActivity,
    EmploymentPeriod,
    EmploymentSector,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.regime.room.rules import SubstituteRoom
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 3, 10)
_COMMERCE = "commercio-confcommercio"


def _context(
    event: WorkEvent, ccnl: str = _COMMERCE, level: str = "4", **facts: object
) -> RunContext:
    facts.setdefault("employer", EmployerProfile(headcount=Headcount(50)))
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl,
        level_code=level,
        opening_state=PeriodState.zero(),
        events=(event,),
        **facts,  # type: ignore[arg-type]
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_the_worked_minimum_is_used_once_across_two_sickness_episodes() -> None:
    """For ordinary net 1,313.72, each advance of 56.20 replaces contributory pay.

    First: 1,393.43 less 135.91 (base 1,393) plus 56.20 = 1,313.72.
    Second: 1,331.18 less 129.86 plus two advances = 1,313.72.
    Each pair of indemnified days would pay 112.39; the gross offsets are
    67.71, then 62.25, because the minimum is not applied a second time.
    """
    first, second = (
        SicknessEpisode(name, date(2026, 3, start), date(2026, 3, end))
        for name, start, end in (("one", 2, 6), ("two", 9, 13))
    )
    hired = date(2020, 1, 1)
    ctx = _context(
        first,
        "vigilanza-privata-assiv",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(60)),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    totals, items, _ = variable_events(
        replace(ctx, request=replace(ctx.request, events=(first, second)))
    )
    assert totals.inps_base == Decimal("-129.96")
    assert [i.amount for i in items if i.item_id.endswith("_intg")] == [
        Decimal("44.68"),
        Decimal("50.14"),
    ]
    assert [i.amount for i in items if i.item_id.endswith("_inps")] == [
        Decimal("56.20"),
        Decimal("56.20"),
    ]


def test_a_trip_uses_the_stated_allowance_and_the_statutory_exemption() -> None:
    """One domestic day at 60.00: only the excess over 46.48 is taxable."""
    event = TravelAllowanceEvent(
        _DAY, 1, True, "none", daily_amount=Decimal(60), tfr_base="none"
    )
    totals, _, _ = variable_events(_context(event))
    assert totals.irpef_base == Decimal("13.52")


def test_a_trip_without_a_stated_amount_uses_the_contractual_band() -> None:
    """Logistica art. 62: 13 hours away with no meals is the 35.02 band."""
    event = TravelAllowanceEvent(
        _DAY, 1, True, "none", hours_away=Decimal(13), night_overlap=False
    )
    _, items, _ = variable_events(
        _context(event, "logistica-trasporto-confetra-viaggiante", "B3")
    )
    assert sum(i.amount for i in items if i.kind == "travel_allowance_item") == Decimal(
        "35.02"
    )


def test_the_availability_allowance_includes_the_extra_months() -> None:
    """Studi art. 58: 1,595.42 x 14/12 x 30% x 1/2 = 279.20."""
    event = IntermittentAvailabilityEvent(_DAY, Decimal("0.5"))
    _, items, _ = variable_events(
        _context(event, "studi-professionali-confprofessioni", "4")
    )
    assert tuple(i.amount for i in items if i.kind == "availability_earning") == (
        Decimal("279.20"),
    )


def test_a_standby_turn_takes_the_contractual_fee() -> None:
    """Sanità privata art. 60: one twelve-hour turn pays 21.69."""
    event = StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(12))
    _, items, _ = variable_events(_context(event, "sanita-privata-aiop-aris", "D"))
    assert tuple(i.amount for i in items) == (Decimal("21.69"),)


def test_work_during_a_night_of_presence_uses_the_non_live_in_table() -> None:
    """Domestic arts. 11 and 14: two BS night hours at 7.45 plus 20%."""
    event = PresenceWorkEvent(_DAY, Decimal(2), Decimal(2), "BS", False)
    _, items, _ = variable_events(
        _context(
            event,
            "lavoro-domestico-convivente",
            "PRESENZA_NOTTE",
            weekly_hours=WeeklyHours(Decimal(30)),
        )
    )
    assert sum(i.amount for i in items) == Decimal("17.88")


def test_electoral_duty_on_a_rest_day_adds_a_daily_quota() -> None:
    """L. 69/1992 art. 1: a Sunday paid at the CCNL quota, 1,781.68 / 26."""
    event = PollingDutyEvent((date(2026, 3, 8),), compensatory_rest=False)
    totals, _, _ = variable_events(_context(event))
    assert totals.tfr_base == Decimal("68.53")


def test_the_cassa_edile_share_adjusts_the_inps_base() -> None:
    """L. 153/1969 art. 12 c. 6: 15% of (90 + 10), less the 10 withheld."""
    event = BilateralFundEvent(_DAY, Decimal(10), Decimal(90))
    totals, _, _ = variable_events(
        _context(
            event,
            "edilizia-ance",
            "3",
            category=WorkerCategory.OPERAIO,
            work_province="IT-MI",
            ordinary_hours_worked=ContributableHours(Decimal(160)),
        )
    )
    assert totals.inps_base == Decimal(5)


def test_notice_not_given_uses_the_employment_seniority_band() -> None:
    """Federmeccanica C3, over ten years: (2,158.26 + 5 x 29.64) x 2.5 x 13/12."""
    hired = date(2016, 1, 1)
    event = NoticeIndemnityEvent(_DAY)
    _, items, _ = variable_events(
        _context(
            event,
            "metalmeccanico-federmeccanica",
            "C3",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(
                hired, _DAY, TerminationCause.DISMISSAL, just_cause=False
            ),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        )
    )
    assert tuple(i.amount for i in items if i.kind == "notice_indemnity_item") == (
        Decimal("6246.66"),
    )


def test_paternity_leave_uses_the_insured_daily_pay() -> None:
    """Art. 29 D.Lgs. 151/2001: (1,800 x 14/12) / 30 at 100%."""
    event = PaternityLeaveEvent((_DAY,), InpsSicknessBase(Decimal(1800), Decimal(0)))
    _, items, _ = variable_events(
        _context(
            event,
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )
    )
    assert tuple(i.amount for i in items if i.kind == "maternity_item") == (
        Decimal(70),
    )


def test_the_productivity_bonus_above_the_income_ceiling_is_ordinary_pay() -> None:
    """Prior-year pay of 80,001 exceeds the 80,000 EUR PdR ceiling."""
    event = BonusEvent(_DAY, Decimal(100), kind="productivity_bonus")
    totals, _, _ = variable_events(
        _context(event, prior_year=PriorYearTaxFacts(employment_income=Decimal(80001)))
    )
    assert totals.substitute_base == Decimal(0)
    assert totals.irpef_base == Decimal(100)


def test_a_qualifying_renewal_uses_only_the_taxable_room_left() -> None:
    """L. 199/2025 c. 7: of the 100 increment, only the 25 left can use 5%."""
    event = BonusEvent(
        _DAY,
        Decimal(100),
        kind="contract_renewal",
        agreement_signed_on=date(2024, 3, 28),
    )
    ctx = _context(
        event,
        sector=EmploymentSector.PRIVATE,
        employer=EmployerProfile(
            headcount=Headcount(50), activity=EmployerActivity.OTHER
        ),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(20000)),
    )
    totals, _, _ = variable_events(
        replace(
            ctx, substitute_room=SubstituteRoom(Decimal(25), Decimal(0), Decimal(0))
        )
    )
    assert totals.renewal_taxed == Decimal(25)
    assert totals.irpef_base == Decimal(75)


def test_arrears_take_the_tax_rate_of_the_declared_biennium() -> None:
    """Both 20,000 EUR years fall wholly in the 23% bracket (TUIR art. 21)."""
    event = ArrearsEvent(
        _DAY,
        Decimal(70),
        reference_period=PeriodId(2025, 2),
        unused_deductions=Decimal(0),
    )
    totals, _, _ = variable_events(
        _context(
            event,
            prior_year=PriorYearTaxFacts(
                net_income_biennio=(Decimal(20000), Decimal(20000))
            ),
        )
    )
    (arrears,) = totals.apart_arrears
    assert arrears.rate == Decimal("0.23")


def test_nurse_overtime_is_taxed_net_of_employee_contributions() -> None:
    """Of 100 EUR cash overtime, 90 remain at the actual contribution rate of 10%."""
    event = OvertimeEvent(_DAY, Decimal(10), Decimal(10), Decimal(1))
    ctx = _context(
        event,
        "sanita-aran",
        "PROFESSIONISTI",
        sector=EmploymentSector.PUBLIC,
        roles=frozenset({"infermiere"}),
    )
    totals, _, _ = variable_events(replace(ctx, nurse_overtime_rate=Decimal("0.10")))
    assert totals.nurse_overtime_taxed == Decimal(90)
    assert totals.irpef_base == Decimal(10)


def test_overtime_without_a_multiplier_uses_the_weekday_band() -> None:
    """Commercio art. 149: one hour up to the 48th in the week adds 15%."""
    event = OvertimeEvent(
        _DAY, Decimal(1), Decimal(20), weekly_hours_before=Decimal(40)
    )
    _, items, _ = variable_events(_context(event))
    assert tuple(i.amount for i in items) == (Decimal(23),)


def test_an_event_before_a_change_uses_the_hours_then_in_force() -> None:
    """Electoral duty before a reduction takes a 26th of the full-time pay."""
    full, half = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
    event = PollingDutyEvent((date(2026, 3, 8),), compensatory_rest=False)
    ctx = _context(
        event,
        weekly_hours=half,
        full_time_weekly_hours=full,
        month_segments=(
            MonthSegment(date(2026, 3, 1), "4", full),
            MonthSegment(date(2026, 3, 16), "4", half),
        ),
    )
    totals, _, _ = variable_events(ctx)
    assert totals.tfr_base == Decimal("68.53")
