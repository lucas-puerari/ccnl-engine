"""Choice of the CCNL supplement band of a night, holiday or shift event."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import (
    SupplementBand,
    SupplementWork,
)
from italian_payroll_engine.working_time.supplement.policies import (
    HOURS_NOT_POSTED,
    _check_max_hours,
    check_shift_exclusivity,
    resolve_supplement,
    supplement_decision,
    supplement_issue,
    work_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_COMMERCIO = load_ccnl("commercio-confcommercio")
_DAY = date(2026, 3, 15)
_CHAIN = MonthlyPayChain(base=Decimal("1680.00"), seniority=Decimal(0), allowances=())
_HOURS = Decimal(8)


def _with_bands(bands: tuple[SupplementBand, ...]) -> CCNL:
    rules = _COMMERCIO.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    supplements = rules.time_supplements.model_copy(update={"supplement_bands": bands})
    work = rules.model_copy(update={"time_supplements": supplements})
    return _COMMERCIO.model_copy(update={"work_rules": work})


def _bands() -> tuple[SupplementBand, ...]:
    rules = _COMMERCIO.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    return rules.time_supplements.supplement_bands


def _role_bands() -> tuple[SupplementBand, ...]:
    """Reserve the 10% Sunday band to a role instead of a sub-sector.

    Returns:
        The bands of every sub-sector and the one of the role.
    """
    return tuple(
        band.model_copy(update={"role": "motorway", "subsectors": ()})
        if band.code == "TDS_DOMENICA_AUTOSTRADE"
        else band
        for band in _bands()
        if not band.subsectors or band.code == "TDS_DOMENICA_AUTOSTRADE"
    )


def _terms(ccnl: CCNL = _COMMERCIO, **changes: object) -> HourlyTerms:
    values: dict[str, object] = {"ccnl": ccnl, "chain": _CHAIN, "roles": frozenset()}
    values.update(changes)
    return HourlyTerms(**values)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("day", "weekly_rest", "patron", "expected"),
    [
        (_DAY, False, None, "12.00"),
        (_DAY, True, None, "40.00"),
        (_DAY, False, "03-15", "40.00"),
        (date(2026, 11, 1), False, None, "40.00"),
        (date(2026, 3, 16), False, None, "40.00"),
    ],
    ids=["ordinary", "weekly-rest", "patron", "named-national", "weekday"],
)
def test_ordinary_sunday_override_keeps_the_festive_rate_elsewhere(
    day: date, weekly_rest: bool, patron: str | None, expected: str
) -> None:
    """EUR 10 hourly x eight hours at 15% only on an ordinary Sunday."""
    kind = HolidayWorkKind.NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST
    original = next(b for b in _role_bands() if b.work is SupplementWork.SUNDAY)
    band = original.model_copy(
        update={
            "work": SupplementWork(kind.value),
            "role": None,
            "ordinary_sunday_rate": Decimal("0.15"),
            "rate": original.rate.model_copy(
                update={
                    "periods": tuple(
                        p.model_copy(update={"value": Decimal("0.50")})
                        for p in original.rate.periods
                    )
                }
            ),
        }
    )
    terms = _terms(
        _with_bands((band,)), sunday_is_rest_day=weekly_rest, patron_saint_day=patron
    )
    event = HolidayWorkEvent(day, hours=_HOURS, kind=kind)
    assert resolve_supplement(event, terms).amount == Decimal(expected)


def _sunday() -> HolidayWorkEvent:
    return HolidayWorkEvent(_DAY, hours=_HOURS, kind=HolidayWorkKind.SUNDAY)


@pytest.mark.parametrize("exclusive", [False, True])
def test_mutually_exclusive_shift_band_claims(exclusive: bool) -> None:
    """Reject two incompatible claims on a date, not unclassified or other work."""
    prototype = _bands()[0]
    first = prototype.model_copy(
        update={
            "code": "first",
            "service": "first",
            "work": SupplementWork.DAY_SHIFT,
            "levels": (),
            "exclusive_with": frozenset({"second"}) if exclusive else frozenset(),
        }
    )
    second = first.model_copy(
        update={"code": "second", "service": "second", "exclusive_with": frozenset()}
    )
    terms = _terms(_with_bands((first, second)))
    day = date(2026, 3, 14)
    a = ShiftWorkEvent(day, shifts=1, kind=ShiftKind.DAY, service="first")
    b = ShiftWorkEvent(day, shifts=1, kind=ShiftKind.DAY, service="second")
    unspecified = ShiftWorkEvent(day, shifts=1)
    unmatched = ShiftWorkEvent(day, shifts=1, kind=ShiftKind.DAY, service="other")
    later = ShiftWorkEvent(
        date(2026, 3, 21), shifts=1, kind=ShiftKind.DAY, service="second"
    )
    # Without an exclusion no date is checked; with one, each claimed date is.
    assert check_shift_exclusivity((a, later), terms) == (2 if exclusive else 0)
    check_shift_exclusivity((_sunday(), unspecified, unmatched, a), terms)
    if exclusive:
        with pytest.raises(
            InvalidInputError, match="first cannot be combined with second"
        ) as caught:
            check_shift_exclusivity((a, _sunday(), unspecified, b), terms)
        assert (caught.value.field, caught.value.feature) == (
            "ShiftWorkEvent.service",
            "shift_work",
        )
    else:
        check_shift_exclusivity((a, b), terms)


def test_every_claim_excluded_by_a_band_is_named() -> None:
    """The error lists each incompatible allowance of the day."""
    prototype = _bands()[0].model_copy(
        update={"work": SupplementWork.DAY_SHIFT, "levels": ()}
    )
    bands = tuple(
        prototype.model_copy(
            update={
                "code": code,
                "service": code,
                "exclusive_with": frozenset(
                    {"second", "third"} if code == "first" else ()
                ),
            }
        )
        for code in ("first", "second", "third")
    )
    events = tuple(
        ShiftWorkEvent(_DAY, shifts=1, kind=ShiftKind.DAY, service=band.code)
        for band in bands
    )

    with pytest.raises(InvalidInputError, match="with second, third on 2026-03-15"):
        check_shift_exclusivity(events, _terms(_with_bands(bands)))


def test_the_role_band_applies_to_its_role() -> None:
    """10% for the holder of the role."""
    terms = _terms(_with_bands(_role_bands()), roles=frozenset({"motorway"}))

    pay = resolve_supplement(_sunday(), terms)

    assert pay.band.code == "TDS_DOMENICA_AUTOSTRADE"
    assert pay.amount == Decimal("8.00")  # 8 x 0.10 x 1680 / 168


def test_without_the_role_the_plain_band_applies() -> None:
    """Art. 153: 30% for a worker holding none of the roles."""
    terms = _terms(_with_bands(_role_bands()))

    assert resolve_supplement(_sunday(), terms).amount == Decimal("24.00")


def test_unknown_roles_leave_the_band_open() -> None:
    """A role band and unstated roles: the caller states the amount."""
    with pytest.raises(InvalidInputError, match=r"Employment\.roles is not") as error:
        resolve_supplement(_sunday(), _terms(_with_bands(_role_bands()), roles=None))

    assert error.value.field == "Employment.roles"


def test_a_band_of_roles_only_needs_one_of_them() -> None:
    """Without a plain band, a worker holding no role has none."""
    only_role = tuple(b for b in _role_bands() if b.code != "TDS_DOMENICA")

    with pytest.raises(MissingRuleError, match="only for the roles"):
        resolve_supplement(_sunday(), _terms(_with_bands(only_role)))


def test_a_band_of_another_level_does_not_apply() -> None:
    """A band reserved to other levels leaves the work without a band."""
    night = next(b for b in _bands() if b.code == "TDS_NOTTURNO")
    other = night.model_copy(update={"levels": ("Q",)})
    terms = _terms(_with_bands((other,)), level_code="4")

    with pytest.raises(MissingRuleError, match="no night supplement band"):
        resolve_supplement(NightShiftEvent(_DAY, hours=_HOURS), terms)


def test_work_of_each_event() -> None:
    """Night, the holiday kind, the shift kind."""
    assert work_of(NightShiftEvent(_DAY, hours=_HOURS)) is SupplementWork.NIGHT
    assert work_of(_sunday()) is SupplementWork.SUNDAY
    shift = ShiftWorkEvent(_DAY, hours=_HOURS, kind=ShiftKind.NIGHT)
    assert work_of(shift) is SupplementWork.NIGHT_SHIFT


@pytest.mark.parametrize("paid_apart", [True, None])
def test_holiday_hours_are_posted_apart(paid_apart: bool | None) -> None:
    """L. 260/1949 art. 5 c. 3: the hours worked on a holiday are paid on top.

    A band that says so and one silent on it both price the 8 hours at the
    hourly base of EUR 10: EUR 80, with no issue.
    """
    holiday = next(b for b in _bands() if b.code == "TDS_FESTIVO")
    band = holiday.model_copy(update={"hours_paid_apart": paid_apart})
    event = HolidayWorkEvent(_DAY, hours=_HOURS)
    pay = resolve_supplement(event, _terms(_with_bands((band,))))

    assert pay.apart == Decimal(80)
    assert pay.posted
    assert supplement_issue(event, pay) is None


def test_sunday_decision_identifies_the_rule_and_each_factor() -> None:
    """Art. 153: eight hours at 30% of EUR 1680 / 168 = EUR 24."""
    event = _sunday()
    terms = _terms()
    pay = resolve_supplement(event, terms)
    decision = supplement_decision(event, pay, terms)

    assert pay.amount == Decimal("24.00")
    assert pay.hours == Decimal(8)
    assert pay.rate == Decimal("0.30")
    assert pay.base is not None
    assert pay.base.rate == Decimal(10)
    assert decision.amount == Decimal("24.00")
    assert decision.capability == "holiday_work"
    assert decision.reason_code == "ccnl_supplement_applied"
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == terms.rule_of(
        "work_rules.time_supplements.supplement_bands[TDS_DOMENICA]"
    )
    assert decision.inputs["work"] == "sunday"
    assert decision.inputs["band_code"] == "TDS_DOMENICA"
    assert decision.inputs["band_supplement"] == Decimal("0.30")
    assert decision.inputs["hours"] == Decimal(8)
    assert decision.inputs["hourly_base_rule"] == terms.rule_of(
        "work_rules.time_supplements.hourly_base_method"
    )
    assert decision.inputs["hours_paid_apart"] == "no"
    assert "per_shift" not in decision.inputs
    assert "shift_divisor" not in decision.inputs
    assert "in_periodic_shift" not in decision.inputs
    assert decision.source == pay.band.provenance.location
    assert decision.source is not None
    assert supplement_issue(event, pay) is None


@pytest.mark.parametrize(
    ("paid_apart", "status", "label", "apart", "message"),
    [
        (False, CalculationStatus.FINAL, "no", 0, None),
        (True, CalculationStatus.FINAL, "yes", 80, None),
        (
            None,
            CalculationStatus.PROVISIONAL,
            "unconfirmed",
            0,
            "does not settle whether the 8 hours",
        ),
    ],
)
def test_hours_apart_decision_and_issue(
    paid_apart: bool | None,
    status: CalculationStatus,
    label: str,
    apart: int,
    message: str | None,
) -> None:
    """The Sunday supplement is EUR 24; the hours apart EUR 80 when due.

    No law settles the Sunday of a worker resting on another day: a band
    silent on it leaves the hours unposted, with the issue.
    """
    band = next(b for b in _bands() if b.code == "TDS_DOMENICA").model_copy(
        update={"hours_paid_apart": paid_apart}
    )
    event = _sunday()
    terms = _terms(_with_bands((band,)))
    pay = resolve_supplement(event, terms)
    decision = supplement_decision(event, pay, terms)
    issue = supplement_issue(event, pay)

    assert decision.amount == Decimal("24.00")
    assert decision.status is status
    assert decision.inputs["hours_paid_apart"] == label
    assert pay.apart == apart
    if apart:
        assert decision.inputs["hours_amount"] == Decimal(apart)
    else:
        assert "hours_amount" not in decision.inputs
    if message is None:
        assert issue is None
    else:
        assert issue is not None
        assert issue.code == HOURS_NOT_POSTED
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.capability == "holiday_work"
        assert issue.cause is IssueCause.RULE
        assert message in issue.message
        assert "2026-03-15" in issue.message
        assert "10.0000" in issue.message
        assert "supplement only, not those hours" in issue.message


def test_missing_shift_kind_reports_the_fact_and_capability() -> None:
    """An unstated shift kind names the missing input, not merely the amount."""
    with pytest.raises(InvalidInputError) as caught:
        resolve_supplement(ShiftWorkEvent(_DAY, hours=_HOURS), _terms())
    error = caught.value
    assert error.field == "ShiftWorkEvent.kind"
    assert error.feature == "shift_work"
    assert str(error) == (
        "ShiftWorkEvent.supplement_amount on 2026-03-15 is not stated and "
        "ShiftWorkEvent.kind is not stated"
    )
    assert error.remediation == (
        "Pass ShiftWorkEvent.kind, or ShiftWorkEvent.supplement_amount."
    )


def test_missing_band_reports_the_event_field_and_date() -> None:
    """An absent night band rejects the night amount on the event date."""
    event = NightShiftEvent(_DAY, hours=_HOURS)
    with pytest.raises(MissingRuleError) as caught:
        resolve_supplement(event, _terms(_with_bands(())))
    error = caught.value
    assert error.feature == "night_work"
    assert error.as_of == _DAY
    assert "NightShiftEvent.supplement_amount is not stated" in str(error)
    assert error.remediation == (
        "Pass NightShiftEvent.supplement_amount: the engine does not derive it here."
    )


def test_missing_shift_fact_names_the_input_not_the_amount() -> None:
    """A restricted Sunday band needs the worker's shift status."""
    band = next(b for b in _bands() if b.code == "TDS_DOMENICA").model_copy(
        update={"excludes_periodic_shift": True}
    )
    event = _sunday()
    with pytest.raises(InvalidInputError) as caught:
        resolve_supplement(event, _terms(_with_bands((band,))))
    error = caught.value
    assert error.field == "HolidayWorkEvent.in_periodic_shift"
    assert error.feature == "holiday_work"
    assert str(error) == (
        "HolidayWorkEvent.supplement_amount on 2026-03-15 is not stated and "
        "whether the worker is a turnista is not stated"
    )
    assert error.remediation == (
        "Pass HolidayWorkEvent.in_periodic_shift, or "
        "HolidayWorkEvent.supplement_amount."
    )


@pytest.mark.parametrize("paid_apart", [False, True, None])
def test_excluded_sunday_band_issue_depends_on_hours(paid_apart: bool | None) -> None:
    """An excluded shift worker gets no premium; unsettled hours still need an issue."""
    band = next(b for b in _bands() if b.code == "TDS_DOMENICA").model_copy(
        update={"excludes_periodic_shift": True, "hours_paid_apart": paid_apart}
    )
    event = HolidayWorkEvent(
        _DAY, hours=_HOURS, kind=HolidayWorkKind.SUNDAY, in_periodic_shift=True
    )
    terms = _terms(_with_bands((band,)))
    pay = resolve_supplement(event, terms)
    decision = supplement_decision(event, pay, terms)

    assert pay.rate == pay.amount == Decimal(0)
    assert decision.inputs["in_periodic_shift"] == "yes"
    issue = supplement_issue(event, pay)
    if paid_apart is False:
        assert decision.status is CalculationStatus.FINAL
        assert decision.inputs["hours_paid_apart"] == "no"
        assert issue is None
    else:
        assert decision.status is CalculationStatus.PROVISIONAL
        assert issue is not None
        assert (issue.code, issue.capability, issue.cause) == (
            HOURS_NOT_POSTED,
            "holiday_work",
            IssueCause.RULE,
        )


@pytest.mark.parametrize(
    ("in_periodic_shift", "rate", "amount", "label"),
    [(True, "0.55", "44.00", "yes"), (False, "0.30", "24.00", "no")],
    ids=["periodic-rate", "ordinary-rate"],
)
def test_restricted_band_uses_the_rate_for_the_workers_shift_status(
    in_periodic_shift: bool, rate: str, amount: str, label: str
) -> None:
    """Eight hours at EUR 10 get 55% in a periodic shift, 30% otherwise."""
    band = next(b for b in _bands() if b.code == "TDS_DOMENICA").model_copy(
        update={
            "excludes_periodic_shift": True,
            "hours_paid_apart": False,
            "periodic_shift_rate": Decimal("0.55"),
        }
    )
    event = HolidayWorkEvent(
        _DAY,
        hours=_HOURS,
        kind=HolidayWorkKind.SUNDAY,
        in_periodic_shift=in_periodic_shift,
    )
    terms = _terms(_with_bands((band,)))

    pay = resolve_supplement(event, terms)

    assert pay.rate == Decimal(rate)
    assert pay.amount == Decimal(amount)
    assert supplement_decision(event, pay, terms).inputs["in_periodic_shift"] == label


@pytest.mark.parametrize(
    ("style", "amount", "rate", "units"),
    [
        ("turn", "50.40", "0.30", 2),
        ("day", "19.38", "0.30", 0),
        ("service", "24", "0.30", 8),
    ],
)
def test_resolve_supplement_units(
    style: str, amount: str, rate: str, units: int
) -> None:
    """Pay two turns, one daily quota, or eight service hours at the correct rate."""
    band = next(b for b in _bands() if b.code == "TDS_DOMENICA")
    updates: dict[str, dict[str, object]] = {
        "turn": {"per_shift": True, "shift_divisor": 20},
        "day": {"per_day": True},
        "service": {"service": "named"},
    }
    plain = band.model_copy(update={"code": "plain"})
    band = band.model_copy(update=updates[style])
    terms = _terms(_with_bands((plain, band) if style == "service" else (band,)))
    event = HolidayWorkEvent(
        _DAY,
        kind=HolidayWorkKind.SUNDAY,
        shifts=2 if style != "service" else None,
        hours=_HOURS if style == "service" else None,
        service="named" if style == "service" else None,
    )
    pay = resolve_supplement(event, terms)
    assert (pay.band, pay.amount, pay.rate, pay.hours) == (
        band,
        Decimal(amount),
        Decimal(rate),
        Decimal(units),
    )
    if style == "turn":
        inputs = supplement_decision(event, pay, terms).inputs
        assert (inputs["per_shift"], inputs["shift_divisor"]) == ("true", Decimal(20))
    elif style == "day":
        # The contract's absence rule divides EUR 1680 by 26; 30% rounds to EUR 19.38.
        assert pay.base is None
        assert pay.daily is not None
        inputs = supplement_decision(event, pay, terms).inputs
        assert inputs["per_day"] == "true"
        assert inputs["daily_divisor"] == Decimal(26)
        assert inputs["daily_quota"] == Decimal(1680) / Decimal(26)
        assert inputs["daily_divisor_rule"] == terms.rule_of("work_rules.absence_rules")


@pytest.mark.parametrize(
    ("monthly", "amount"),
    [("1946.83", "34.76"), ("1946.84", "34.77"), ("1946.85", "34.77")],
)
def test_an_exact_half_cent_is_not_lost_to_the_hourly_division(
    monthly: str, amount: str
) -> None:
    """Six hours at 50% over 168 straddle 34.765."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    terms = _terms(ccnl, chain=replace(_CHAIN, base=Decimal(monthly)))
    event = HolidayWorkEvent(_DAY, hours=Decimal(6), kind=HolidayWorkKind.NIGHT_SUNDAY)

    assert resolve_supplement(event, terms).amount == Decimal(amount)


def test_a_band_paid_by_the_hour_asks_for_the_hours() -> None:
    """Two turns alone do not price an hourly band: no silent zero."""
    band = next(b for b in _bands() if b.code == "TDS_DOMENICA")
    event = HolidayWorkEvent(_DAY, kind=HolidayWorkKind.SUNDAY, shifts=2)
    with pytest.raises(InvalidInputError) as raised:
        resolve_supplement(event, _terms(_with_bands((band,))))
    error = raised.value
    assert (error.field, error.feature) == ("HolidayWorkEvent.hours", "holiday_work")
    assert str(error) == (
        "HolidayWorkEvent.supplement_amount on 2026-03-15 is not stated and "
        "the band pays the hour, not the turn"
    )


def test_resolve_supplement_passes_hourly_error_context() -> None:
    """The missing base names the correct caller field, feature and day."""
    with pytest.raises(MissingRuleError) as raised:
        resolve_supplement(NightShiftEvent(_DAY, hours=_HOURS), _terms(chain=None))
    error = raised.value
    assert (error.as_of, error.feature) == (_DAY, "night_work")
    assert "NightShiftEvent.supplement_amount" in error.detail
    assert error.remediation == (
        "Pass NightShiftEvent.supplement_amount: the engine does not derive it here."
    )


@pytest.mark.parametrize(("hours", "limit"), [(None, 8), (9, None), (8, 8), (9, 8)])
def test_max_hours(hours: int | None, limit: int | None) -> None:
    """Only a stated duration above a stated cap is rejected."""
    event = NightShiftEvent(
        _DAY, hours=None if hours is None else Decimal(hours), shifts=1
    )
    band = next(b for b in _bands() if b.code == "TDS_NOTTURNO").model_copy(
        update={"max_hours": None if limit is None else Decimal(limit)}
    )
    if hours == 9 and limit == 8:
        with pytest.raises(InvalidInputError) as raised:
            _check_max_hours(event, band, "night_work")
        with pytest.raises(InvalidInputError) as resolved:
            resolve_supplement(event, _terms(_with_bands((band,))))
        for error in (raised.value, resolved.value):
            assert (error.field, error.feature) == (
                "NightShiftEvent.hours",
                "night_work",
            )
            assert str(error) == "9 ordinary hours exceed the band limit of 8"
            assert error.remediation == (
                "State eligible ordinary hours and excess hours as separate events."
            )
    else:
        _check_max_hours(event, band, "night_work")


def test_unrestricted_night_band_does_not_request_shift_status() -> None:
    """A night band without the shift exclusion has no turnista input."""
    event = NightShiftEvent(_DAY, hours=_HOURS)
    terms = _terms()
    pay = resolve_supplement(event, terms)
    decision = supplement_decision(event, pay, terms)

    assert decision.amount == Decimal("12.00")  # 8 x 15% x EUR 10
    assert decision.inputs["work"] == "night"
    assert "in_periodic_shift" not in decision.inputs
