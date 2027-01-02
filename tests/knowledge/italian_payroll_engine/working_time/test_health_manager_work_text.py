"""March 2026 hours and authorised turns under the Area Sanità agreements."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    StandbyEvent,
    StandbyKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.policies import resolve_supplement
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

_DAY = date(2026, 3, 10)
_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"


def _march(
    agreement: str, *events: WorkEvent, roles: frozenset[str] = frozenset()
) -> PeriodResult:
    """Calculate a complete March payroll for the authorised input facts.

    Returns:
        The payroll result with postings for the supplied events.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=agreement,
                level_code="DIRIGENTE",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2021, 1, 1), None),
                pension_fund=NoPensionFund(),
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
            facts=PeriodFacts(events=events),
        )
    )


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(OvertimeEvent(_DAY, Decimal(3)), "92.16", id="overtime-day"),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(3), kind=OvertimeKind.NIGHT),
            "104.19",
            id="overtime-night",
        ),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(3), kind=OvertimeKind.HOLIDAY),
            "104.19",
            id="overtime-holiday",
        ),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(3), kind=OvertimeKind.NIGHT_HOLIDAY),
            "120.21",
            id="overtime-night-holiday",
        ),
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(4)), "10.96", id="ordinary-night"
        ),
        pytest.param(
            HolidayWorkEvent(_DAY, hours=Decimal(4)), "10.20", id="ordinary-holiday"
        ),
        pytest.param(
            StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(4)),
            "8.00",
            id="short-standby",
        ),
        pytest.param(
            StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(12)),
            "24.00",
            id="full-standby",
        ),
        pytest.param(
            ShiftWorkEvent(
                _DAY, kind=ShiftKind.NIGHT, shifts=1, service="ordinary_guard"
            ),
            "100.00",
            id="ordinary-guard",
        ),
        pytest.param(
            ShiftWorkEvent(
                _DAY, kind=ShiftKind.NIGHT, shifts=1, service="emergency_guard"
            ),
            "120.00",
            id="emergency-guard",
        ),
        pytest.param(
            ShiftWorkEvent(
                _DAY, kind=ShiftKind.NIGHT, shifts=1, service="additional_guard"
            ),
            "640.00",
            id="additional-guard",
        ),
        pytest.param(
            ShiftWorkEvent(
                _DAY,
                kind=ShiftKind.DAY,
                hours=Decimal("2.5"),
                service="additional_service",
            ),
            "200.00",
            id="additional-hours",
        ),
    ],
)
def test_price_of_an_authorised_event(
    agreement: str, event: WorkEvent, amount: str
) -> None:
    """Three overtime hours at 30.72, 34.73 or 40.07 (Art. 8).

    Four ordinary hours at 2.74 or 2.55 (Art. 77); standby 4 or 12 x 2 (Art.
    30); one guard at 100, 120 or 640 (Arts. 29 and 21); 2.5 x 80 (Art. 21).
    """
    assert paid(_march(agreement, event), "_evt0") == Decimal(amount)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("service", "hours", "amount"),
    [
        pytest.param("ordinary_guard", "6", "50.00", id="ordinary-half"),
        pytest.param("ordinary_guard", "9", "75.00", id="ordinary-nine-hours"),
        pytest.param("ordinary_guard", "12", "100.00", id="ordinary-whole"),
        pytest.param("emergency_guard", "6", "60.00", id="emergency-half"),
        pytest.param("emergency_guard", "9", "90.00", id="emergency-nine-hours"),
        pytest.param("emergency_guard", "12", "120.00", id="emergency-whole"),
    ],
)
def test_short_daytime_guard_is_prorated(
    agreement: str, service: str, hours: str, amount: str
) -> None:
    """Art. 29 c. 6 (CCNL of 23 January 2024, p. 53): a guard is twelve hours.

    A shorter daytime turn, of six hours at least, is paid in proportion:
    6/12 and 9/12 of 100 are 50 and 75, of 120 they are 60 and 90. At night
    the clause has no proportion, so the same hours are paid whole.
    """
    day = ShiftWorkEvent(
        _DAY, kind=ShiftKind.DAY, shifts=1, hours=Decimal(hours), service=service
    )
    assert paid(_march(agreement, day), "_evt0") == Decimal(amount)
    night = replace(day, kind=ShiftKind.NIGHT)
    whole = {"ordinary_guard": 100, "emergency_guard": 120}[service]
    assert paid(_march(agreement, night), "_evt0") == Decimal(whole)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_daytime_guard_under_six_hours_is_no_guard(agreement: str) -> None:
    """Art. 29 c. 6: the shorter turns are "comunque non inferiori a sei ore"."""
    event = ShiftWorkEvent(
        _DAY,
        kind=ShiftKind.DAY,
        shifts=1,
        hours=Decimal("5.5"),
        service="ordinary_guard",
    )
    with pytest.raises(InvalidInputError, match="no turn under 6 hours"):
        _march(agreement, event)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_earlier_additional_guard(agreement: str) -> None:
    """One authorised late guard: 480 in March 2020, 640 in March 2024."""
    terms = HourlyTerms(ccnl=load_ccnl(agreement), level_code="DIRIGENTE")
    for year, amount in [(2020, 480), (2024, 640)]:
        event = ShiftWorkEvent(
            date(year, 3, 1), kind=ShiftKind.NIGHT, shifts=1, service="additional_guard"
        )
        assert resolve_supplement(event, terms).amount == Decimal(amount)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("service", "hours", "amount"),
    [("over_half_shift", 6, "17.82"), ("half_shift", 4, "8.91"), ("night", 4, "10.96")],
)
def test_earlier_night_and_holiday_pay(
    agreement: str, service: str, hours: int, amount: str
) -> None:
    """Art. 98: on an eight-hour rota, six holiday hours pay 17.82.

    Four holiday hours pay 8.91; four ordinary night hours pay 4 x 2.74.
    """
    terms = HourlyTerms(ccnl=load_ccnl(agreement), level_code="DIRIGENTE")
    holiday = date(2020, 12, 8)
    event = (
        NightShiftEvent(date(2020, 12, 9), hours=Decimal(hours))
        if service == "night"
        else HolidayWorkEvent(holiday, service=service, hours=Decimal(hours), shifts=1)
    )
    assert resolve_supplement(event, terms).amount == Decimal(amount)


@pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran")
@pytest.mark.parametrize("hours", [6, 12])
def test_emergency_presence_prorates_the_turn(hours: int) -> None:
    """Art. 79: EUR 12 per 12 hours, so EUR 6 for a half turn."""
    event = ShiftWorkEvent(
        _DAY, kind=ShiftKind.DAY, hours=Decimal(hours), service="emergency_presence"
    )
    assert paid(_march(_MEDICAL, event), "_evt0") == Decimal(hours)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("roles", "code"),
    [
        (
            {"specialista_radiologico", "esposizione_radiologica_permanente"},
            "IND_RISCHIO_RADIOLOGICO_SPECIALISTA",
        ),
        ({"esposizione_radiologica_permanente"}, "IND_RISCHIO_RADIOLOGICO_ESPOSTO"),
        ({"ufficiale_polizia_giudiziaria"}, "IND_POLIZIA_GIUDIZIARIA"),
    ],
)
def test_monthly_working_condition_allowance(
    agreement: str, roles: set[str], code: str
) -> None:
    """Art. 78: 103.29 a month, not twice; Art. 19: 1,239.48 / 12 = 103.29."""
    result = _march(agreement, roles=frozenset(roles))
    lines = {
        item.item_id: item.amount
        for item in result.pay_items
        if item.item_id.startswith(("allowance_IND_RISCHIO", "allowance_IND_POLIZIA"))
    }
    assert lines == {f"allowance_{code}_2026-03-regular": Decimal("103.29")}


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_previous_working_condition_rates(agreement: str) -> None:
    """March 2020: the historical monthly police and radiology rates."""
    level = load_ccnl(agreement).level_by_code("DIRIGENTE")
    march = date(2020, 3, 1)
    rates = {a.code: a.monthly for a in level.fixed_allowances}
    assert rates["IND_POLIZIA_GIUDIZIARIA"].value_at(march) == Decimal(80)
    assert rates["IND_RISCHIO_RADIOLOGICO_SPECIALISTA"].value_at(march) == Decimal(
        "103.29"
    )
    assert rates["IND_RISCHIO_RADIOLOGICO_ESPOSTO"].value_at(march) == Decimal("103.29")


@pytest.mark.census("dirigenza-sanitaria-area-sanita-aran")
def test_two_hours_not_recovered_are_priced_over_156() -> None:
    """2019-2021 art. 59 c. 4: 2 x (3,846.60 + 124.19 + 38.47) / 156 = 51.40."""
    absence = AbsenceEvent(
        _DAY,
        Decimal(2),
        reason="unrecovered_permission",
        no_pay_due=False,
        suspends_accrual=False,
    )

    assert paid(_march(_HEALTH, absence), "_evt0") == Decimal("51.40")
