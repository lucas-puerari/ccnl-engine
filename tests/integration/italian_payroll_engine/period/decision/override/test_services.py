"""Values the caller supplies in place of a rule are flagged, not sourced.

Metalmeccanico (bundled work rules): weekday overtime band OT_DIURNO 25%,
night band OT_NOTTURNO 50%, holiday band OT_FESTIVO 55%, hourly divisor
173.  A sick pay amount overrides the native sickness capability.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.capability.trace.models import TraceState
from italian_payroll_engine.capability.trace.services import (
    build_traces,
    caller_supplied_fields,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import DecisionOrigin
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    ArrearsEvent,
    BilateralFundEvent,
    BonusEvent,
    CallBackEvent,
    FringeEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    SeparateWorkEvent,
    ShiftWorkEvent,
    SickLeaveEvent,
    TerminationTFREvent,
    TfrAdvanceEvent,
    TravelAllowanceEvent,
    WelfareEvent,
)
from italian_payroll_engine.event.types import WORK_EVENT_TYPES
from italian_payroll_engine.events import (
    AbsentTeammateEvent,
    BoardLodgingEvent,
    BoardTakenEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    ExtraordinaryLeaveEvent,
    FlexibilityWeekEvent,
    GenderViolenceLeaveEvent,
    HardshipWorkEvent,
    HourlyParentalLeaveEvent,
    IntermittentAvailabilityEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MealIndennityEvent,
    MedicalVisitEvent,
    MilitaryRecallEvent,
    MonthlyRateiEvent,
    NoticeIndemnityEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    PieceworkEvent,
    PollingDutyEvent,
    PresenceWorkEvent,
    ReinstatementBackpayEvent,
    SicknessEpisode,
    StandbyEvent,
    StudyPermitEvent,
    TrainingHoursEvent,
    WageSupportEvent,
    WeatherStopEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import NoPensionFund, Permanent, Weekday
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.decision.override.services import (
    _RULES,
    CALLER_DECLARED_AMOUNT,
    CALLER_OVERRIDE,
    CALLER_SUPPLIED_AMOUNT,
    CALLER_SUPPLIED_CAPABILITIES,
    CALLER_SUPPLIED_RATE,
    NOT_IN_BUNDLE,
    _amount,
    _value,
    bundle_value,
    caller_supplied_decisions,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.event.facade import WorkEvent

_CCNL = load_ccnl("metalmeccanico-federmeccanica")
_BARE = _CCNL.model_copy(update={"work_rules": None})
_DAY = date(2026, 3, 10)
_OVERTIME = OvertimeEvent(_DAY, Decimal(10), Decimal("15.00"), Decimal("1.25"))


def _only(events: tuple[WorkEvent, ...], ccnl: CCNL = _CCNL) -> CalculationDecision:
    (decision,) = caller_supplied_decisions(events, ccnl)
    return decision


class TestOvertimeRun:
    """A run with overtime at a caller multiplier of 1.25."""

    result = calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            events=(_OVERTIME,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    def test_decision_flags_the_caller_fields(self) -> None:
        """The multiplier and hourly rate are caller-supplied, with no source."""
        (decision,) = (d for d in self.result.decisions if d.capability == "overtime")
        assert decision.origin is DecisionOrigin.CALLER_SUPPLIED
        assert decision.reason_code == CALLER_SUPPLIED_RATE
        assert decision.source is None
        assert decision.rule == "request:events[0].OvertimeEvent"
        assert decision.inputs["fields"] == "hourly_rate,multiplier"
        assert decision.inputs["multiplier"] == Decimal("1.25")

    def test_bundle_band_is_listed_for_comparison(self) -> None:
        """The CCNL weekday band (15%) is shown next to the caller's 25%."""
        (decision,) = (d for d in self.result.decisions if d.capability == "overtime")
        assert decision.inputs["bundle_band[OT_DIURNO]"] == Decimal("0.25")
        assert decision.inputs["caller_supplement"] == Decimal("0.25")
        assert decision.inputs["bundle_hourly_divisor"] == Decimal(173)

    def test_amount_keeps_the_caller_multiplier(self) -> None:
        """10 h * 15.00 * 1.25 = 187.50 is posted, not the CCNL 15%."""
        overtime = [
            e
            for e in self.result.ledger_entries
            if e.pay_item_kind == "overtime_earning"
        ]
        assert [e.amount for e in overtime] == [Decimal("187.50")]
        (decision,) = (d for d in self.result.decisions if d.capability == "overtime")
        assert decision.amount == Decimal("187.50")
        assert overtime[0].account is AccountKind.CASH_EARNINGS

    def test_report_shows_the_capability_as_caller_supplied(self) -> None:
        """The report lists the fields; no provenance status is claimed."""
        report = self.result.capability_report
        assert report.caller_supplied == {"overtime": ("hourly_rate", "multiplier")}
        assert "overtime" not in report.rule_sources

    def test_trace_still_follows_the_event(self) -> None:
        """Overtime is traced from its event, as before: computed, no gap."""
        executed = frozenset({"overtime"})
        traces = {
            t.feature: t.state for t in build_traces(self.result.decisions, executed)
        }
        assert traces["overtime"] is TraceState.COMPUTED
        assert all(g.feature != "overtime" for g in self.result.capability_report.gaps)
        idle = {
            t.feature: t.state for t in build_traces(self.result.decisions, frozenset())
        }
        assert idle["overtime"] is TraceState.SKIPPED


@pytest.mark.parametrize(
    ("event", "capability", "reason", "fields"),
    [
        (
            NightShiftEvent(_DAY, Decimal("30.00")),
            "night_work",
            CALLER_SUPPLIED_AMOUNT,
            "supplement_amount",
        ),
        (
            ShiftWorkEvent(_DAY, Decimal("12.00")),
            "shift_work",
            CALLER_SUPPLIED_AMOUNT,
            "supplement_amount",
        ),
        (
            AbsenceEvent(_DAY, Decimal(8), Decimal("12.00")),
            "absence",
            CALLER_SUPPLIED_RATE,
            "hourly_rate",
        ),
        (
            SickLeaveEvent(_DAY, Decimal("100.00")),
            "sickness",
            CALLER_OVERRIDE,
            "amount",
        ),
        (BonusEvent(_DAY, Decimal(500)), "bonus", CALLER_DECLARED_AMOUNT, "amount"),
        (
            WelfareEvent(_DAY, Decimal(200)),
            "welfare",
            CALLER_DECLARED_AMOUNT,
            "amount",
        ),
        (
            ReinstatementBackpayEvent(
                _DAY,
                date(2026, 1, 1),
                date(2026, 1, 31),
                Decimal(0),
                Decimal("0.23"),
            ),
            "contract_renewal_arrears",
            CALLER_SUPPLIED_RATE,
            "separate_tax_rate",
        ),
        (
            ArrearsEvent(_DAY, Decimal(300), Decimal("0.23")),
            "contract_renewal_arrears",
            CALLER_SUPPLIED_RATE,
            "separate_tax_rate",
        ),
        (
            BilateralFundEvent(_DAY, Decimal(5), Decimal(10)),
            "bilateral_funds",
            CALLER_SUPPLIED_AMOUNT,
            "employee_amount,employer_amount",
        ),
        (
            TerminationTFREvent(_DAY, Decimal(9000), Decimal("0.23")),
            "termination_tfr",
            CALLER_OVERRIDE,
            "amount,separate_tax_rate",
        ),
        (
            TerminationTFREvent(_DAY, separate_tax_rate=Decimal("0.23")),
            "termination_tfr",
            CALLER_OVERRIDE,
            "separate_tax_rate",
        ),
    ],
)
def test_each_event_type_is_flagged(
    event: WorkEvent, capability: str, reason: str, fields: str
) -> None:
    """Every event with a caller value records one caller-supplied decision."""
    decision = _only((event,))
    assert decision.capability == capability
    assert decision.reason_code == reason
    assert decision.inputs["fields"] == fields
    substitute = reason not in {CALLER_DECLARED_AMOUNT, CALLER_OVERRIDE}
    assert (capability in CALLER_SUPPLIED_CAPABILITIES) is substitute


def test_amounts_follow_the_caller_values() -> None:
    """Absence 8 h * 12.00 = -96.00; bilateral 5 + 10; welfare as declared."""
    decisions = caller_supplied_decisions(
        (
            AbsenceEvent(_DAY, Decimal(8), Decimal("12.00")),
            BilateralFundEvent(_DAY, Decimal(5), Decimal(10)),
            WelfareEvent(_DAY, Decimal(200)),
        ),
        _CCNL,
    )
    assert [d.amount for d in decisions] == [
        Decimal("-96.00"),
        Decimal(15),
        Decimal(200),
    ]


def test_a_tfr_settlement_the_engine_computes_records_no_caller_value() -> None:
    """Without a caller payout or rate the settlement is the engine's."""
    assert caller_supplied_decisions((TerminationTFREvent(_DAY),), _CCNL) == ()


def test_fringe_benefit_keeps_its_own_decision() -> None:
    """A fringe benefit records its fringe_benefit decision only."""
    assert caller_supplied_decisions((FringeEvent(_DAY, Decimal(100)),), _CCNL) == ()


def test_supplement_bands_match_their_work() -> None:
    """Each compares with the supplement bands of its work."""
    night = _only((NightShiftEvent(_DAY, Decimal(30)),))
    holiday = _only((HolidayWorkEvent(_DAY, Decimal(30)),))
    shift = _only((ShiftWorkEvent(_DAY, Decimal(12)),))
    assert night.inputs["bundle_band[FED_NOTTURNO_OLTRE_22]"] == Decimal("0.30")
    assert holiday.inputs["bundle_band[FED_FESTIVO]"] == Decimal("0.50")
    assert "bundle_band[OT_FESTIVO]" not in holiday.inputs
    assert shift.inputs["bundle_band[FED_NOTTURNO_TURNI]"] == Decimal("0.25")


def test_a_ccnl_without_the_band_says_so() -> None:
    """Agenti immobiliari has no night band."""
    ccnl = load_ccnl("agenti-immobiliari-fiaip")
    night = _only((NightShiftEvent(_DAY, Decimal(30)),), ccnl)
    assert night.inputs["bundle_band"] == NOT_IN_BUNDLE


def test_shift_without_kind_compares_with_every_shift_band() -> None:
    """A chimica shift of no stated kind lists the day-shift band."""
    chimica = load_ccnl("chimica-farmaceutica-federchimica")
    shift = _only((ShiftWorkEvent(_DAY, Decimal(12)),), chimica)
    assert shift.inputs["bundle_band[CHIM_TURNO_DIURNO]"] == Decimal("0.04")


@pytest.mark.parametrize(
    ("rest_day", "amount"),
    [(Weekday.SUNDAY, "178.90"), (Weekday.MONDAY, "171.23")],
    ids=["sunday", "monday"],
)
def test_a_caller_rate_follows_the_tiers_of_the_rest_day(
    rest_day: Weekday, amount: str
) -> None:
    """Termali art. 24, 10 h at EUR 10 on a Sunday night: 8 at 65%, 2 at 100%.

    The premium is on the quota of c. XII, not on the caller's hour: 100 +
    10.9586 x (8 x 0.65 + 2 x 1.00).  For a worker who rests on Monday the
    hours worked before are not known: NIGHT_HOLIDAY takes the first tier
    alone, 65%.
    """
    event = OvertimeEvent(
        date(2026, 3, 15), Decimal(10), Decimal(10), kind=OvertimeKind.NIGHT_HOLIDAY
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="2",
                contract_type=Permanent(),
                seniority=new_hire(),
                weekly_rest_day=rest_day,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    (decision,) = [d for d in result.decisions if d.reason_code == CALLER_SUPPLIED_RATE]
    (paid,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert decision.amount == paid.amount == Decimal(amount)


def test_values_left_to_the_ccnl_are_not_caller_supplied() -> None:
    """Without a caller value no decision is listed; a multiplier alone is."""
    derived = OvertimeEvent(_DAY, Decimal(2))
    assert caller_supplied_decisions((derived,), _CCNL) == ()
    holiday = HolidayWorkEvent(_DAY, hours=Decimal(8))
    assert caller_supplied_decisions((holiday,), _CCNL) == ()


def test_without_work_rules_nothing_is_in_the_bundle() -> None:
    """A CCNL without work rules offers no band."""
    overtime = _only((_OVERTIME,), _BARE)
    assert overtime.inputs["bundle_band"] == NOT_IN_BUNDLE


def test_sick_pay_override_is_reported_as_a_caller_value() -> None:
    """The override of the native sickness capability is a caller field."""
    decisions = caller_supplied_decisions(
        (SickLeaveEvent(_DAY, Decimal("100.00")),), _CCNL
    )
    assert caller_supplied_fields(decisions) == {"sickness": ("amount",)}
    assert decisions[0].amount == Decimal("100.00")


def test_bundle_value_before_the_series_is_not_in_bundle() -> None:
    """A date before the first period has no bundled value."""
    series = TimeSeries.model_validate({
        "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "173"}]
    })
    assert bundle_value(series, date(2019, 12, 31)) == NOT_IN_BUNDLE
    assert bundle_value(series, _DAY) == Decimal(173)


def test_report_leaves_out_declared_amounts() -> None:
    """A welfare amount is a fact; the absence hourly rate stands for a rule."""
    decisions = caller_supplied_decisions(
        (
            WelfareEvent(_DAY, Decimal(200)),
            AbsenceEvent(_DAY, Decimal(8), Decimal("12.00")),
        ),
        _CCNL,
    )
    assert caller_supplied_fields(decisions) == {"absence": ("hourly_rate",)}


#: Events whose fields are facts of the employment, not values in place of a
#: rule: dates, quantities, and the pay of an earlier month the run does not
#: hold (a base the engine can compute and the event leaves out is a missing
#: fact, one it cannot compute an engine limitation).  A fringe benefit
#: records its own decision.
_FACTS_ONLY = frozenset({
    CallBackEvent,
    SeparateWorkEvent,
    StandbyEvent,
    IntermittentAvailabilityEvent,
    SicknessEpisode,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    GenderViolenceLeaveEvent,
    MilitaryRecallEvent,
    WageSupportEvent,
    WeatherStopEvent,
    MonthlyRateiEvent,
    ParentalLeaveEvent,
    DisabilityPermitEvent,
    NursingRestEvent,
    HourlyParentalLeaveEvent,
    NoticeIndemnityEvent,
    ExtraordinaryLeaveEvent,
    WorkInjuryEvent,
    FringeEvent,
    LeaveTakenEvent,
    FlexibilityWeekEvent,
    BoardLodgingEvent,
    MealIndennityEvent,
    HardshipWorkEvent,
    TrainingHoursEvent,
    PollingDutyEvent,
    StudyPermitEvent,
    DisciplinaryFineEvent,
    MedicalVisitEvent,
    TfrAdvanceEvent,
    PresenceWorkEvent,
    PieceworkEvent,
    AbsentTeammateEvent,
})


def test_every_public_event_is_classified() -> None:
    """Each event either records its caller values or states only facts.

    A new event type, or one that gains a value in place of a rule, must be
    added to the caller rules or to the facts-only events on purpose.
    """
    assert set(_RULES).isdisjoint(_FACTS_ONLY)
    assert set(WORK_EVENT_TYPES) == set(_RULES) | _FACTS_ONLY


def test_a_local_board_price_is_a_caller_value() -> None:
    """The stated meal price stands for the CCNL one; the CCNL price does not."""
    decisions = caller_supplied_decisions(
        (
            BoardTakenEvent(_DAY, meals=2, breakfasts=3, meal_price=Decimal(2)),
            BoardTakenEvent(_DAY, meals=5),
        ),
        _CCNL,
    )

    assert caller_supplied_fields(decisions) == {"board_price": ("meal_price",)}
    assert decisions[0].amount == Decimal("4.00")


def test_travel_amount_multiplies_daily_amount_by_days() -> None:
    """Three days at 12.50 per day give 37.50."""
    event = TravelAllowanceEvent(_DAY, 3, True, "none", Decimal("12.50"))
    assert _only((event,)).amount == Decimal("37.50")


def test_travel_amount_without_daily_amount_is_zero() -> None:
    """The caller-value amount has no daily contribution when unstated."""
    event = TravelAllowanceEvent(_DAY, 3, True, "none")
    assert _amount(event) == Decimal("0.00")


def test_non_decimal_value_is_converted_to_text() -> None:
    """Non-decimal values are represented as text in decision inputs."""
    assert _value(42) == "42"


def test_a_local_live_in_value_is_a_caller_value() -> None:
    """A provincial value of the live-in board stands for the CCNL share."""
    (decision,) = caller_supplied_decisions(
        (BoardTakenEvent(_DAY, live_in="lodging", live_in_value=Decimal("150.00")),),
        _CCNL,
    )

    assert caller_supplied_fields((decision,)) == {"board_price": ("live_in_value",)}
    assert decision.amount == Decimal("150.00")
