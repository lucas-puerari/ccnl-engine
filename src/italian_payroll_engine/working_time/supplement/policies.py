"""Supplement of ordinary night, holiday and shift hours from the CCNL band.

A night, holiday or shift event without ``supplement_amount`` is paid
``rate * hours * hourly base`` (or ``rate * hours`` for a fixed per-hour
allowance): the band of its work in
``work_rules.time_supplements.supplement_bands`` and the hourly base of
:mod:`~italian_payroll_engine.working_time.hourly.policies`.  The band is the one in
force on the event date, of the worker's level, and of a role the worker
holds; without such a role, the band that names none.  When a CCNL has a
band reserved to a role and the request does not state the roles, the band
cannot be chosen.

The engine posts the supplement (the maggiorazione) only.  A band whose
CCNL pays the hours too on top of the monthly pay, or does not settle it, makes
the run provisional with issue ``supplement_hours_not_posted``.

A CCNL without a band of the work is not derived: the caller states the amount.
The bundle leaves out a band whose rate depends on facts the request does not
carry or whose text is unconfirmed; the coverage notes of the CCNL say which.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.hourly.policies import BASE_PATH, PIECEWORK
from italian_payroll_engine.working_time.hourly.validators import (
    Unstated,
    reject_underived,
)
from italian_payroll_engine.working_time.inputs import ShiftKind
from italian_payroll_engine.working_time.supplement.bands.rules import band_for
from italian_payroll_engine.working_time.supplement.base.rules import band_base
from italian_payroll_engine.working_time.supplement.daily.rules import day_pay
from italian_payroll_engine.working_time.supplement.models import SupplementWork
from italian_payroll_engine.working_time.supplement.turn.rules import shift_pay

if TYPE_CHECKING:
    import datetime as dt

    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.working_time.hourly.policies import (
        HourlyBase,
        HourlyTerms,
    )
    from italian_payroll_engine.working_time.supplement.daily.rules import DailyQuota
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

__all__ = [
    "HOURS_NOT_POSTED",
    "SUPPLEMENT_APPLIED",
    "SupplementPay",
    "resolve_supplement",
    "supplement_rule",
    "work_of",
]

#: Reason of the decision of a supplement derived from the CCNL band.
SUPPLEMENT_APPLIED = "ccnl_supplement_applied"
#: Issue of a band whose hours themselves the engine does not post.
HOURS_NOT_POSTED = "supplement_hours_not_posted"

type SupplementEvent = NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent

_FEATURES: dict[type, str] = {
    NightShiftEvent: "night_work",
    HolidayWorkEvent: "holiday_work",
    ShiftWorkEvent: "shift_work",
}
_SHIFTS = {
    ShiftKind.DAY: SupplementWork.DAY_SHIFT,
    ShiftKind.NIGHT: SupplementWork.NIGHT_SHIFT,
}
_SUNDAY = 6
_PAID_APART = {True: "yes", False: "no", None: "unconfirmed"}


def work_of(event: SupplementEvent) -> SupplementWork | None:
    """Return the work a supplement event pays.

    Returns:
        Night work (before 22:00 when the event says so), the holiday work
        of its kind, or the shift of its kind;
        ``None`` for a shift event that states no kind.
    """
    if isinstance(event, NightShiftEvent):
        return SupplementWork.NIGHT_EARLY if event.before_22 else SupplementWork.NIGHT
    if isinstance(event, HolidayWorkEvent):
        return SupplementWork(event.kind.value)
    return None if event.kind is None else _SHIFTS[event.kind]


def check_shift_exclusivity(events: tuple[WorkEvent, ...], terms: HourlyTerms) -> int:
    """Reject simultaneous claims for shift allowances declared incompatible.

    Returns:
        The number of dates with resolved claims checked for conflicts.

    Raises:
        InvalidInputError: When both named allowances are claimed on one day.
    """
    supplements = terms.supplements
    if supplements is None or not any(
        b.exclusive_with for b in supplements.supplement_bands
    ):
        return 0
    claims: dict[dt.date, dict[str, SupplementBand]] = {}
    for event in events:
        if not isinstance(event, ShiftWorkEvent | NightShiftEvent):
            continue
        work = work_of(event)
        if work is None:
            continue
        found = band_for(terms, work, event.event_date, event.service)
        if isinstance(found, tuple):
            band, _ = found
            claims.setdefault(event.event_date, {})[band.code] = band
    for day, by_code in claims.items():
        for band in by_code.values():
            if conflict := sorted(band.exclusive_with.intersection(by_code)):
                names = ", ".join(conflict)
                msg = f"{band.code} cannot be combined with {names} on {day}"
                raise InvalidInputError(
                    msg, field="ShiftWorkEvent.service", feature="shift_work"
                )
    return len(claims)


def supplement_rule(terms: HourlyTerms, band: SupplementBand) -> str:
    """Return the rule identifier of ``band``.

    Returns:
        ``<ruleset>:work_rules.time_supplements.supplement_bands[<code>]``.
    """
    return terms.rule_of(f"work_rules.time_supplements.supplement_bands[{band.code}]")


@dataclass(frozen=True)
class SupplementPay:
    """The supplement of an event and what it is computed from.

    Attributes:
        amount: ``rate * hours * hourly base`` (or ``rate * hours``), in cents.
        band: The CCNL band applied.
        rate: Its rate on the event date.
        hours: Hours of the event.
        base: The hourly base, absent for fixed per-hour allowances.
        daily: The daily quota of a band paid per day, else ``None``.
    """

    amount: Decimal
    band: SupplementBand
    rate: Decimal
    hours: Decimal
    base: HourlyBase | None
    daily: DailyQuota | None = None

    @property
    def apart(self) -> Decimal:
        """Hours paid on top of the monthly pay, without a piecework minimum.

        A band paid per day pays them at the hour of the elements of its
        daily quota.
        """
        base = self.daily.base if self.base is None and self.daily else self.base
        if not self.band.paid_apart or base is None:
            return Decimal(0)
        return money(base.without({PIECEWORK}).hour_rate * self.hours)

    @property
    def posted(self) -> bool:
        """Whether the engine posts all the event is due, at a settled rate."""
        if self.band.paid_apart is False:
            return True
        unresolved = self.band.excludes_periodic_shift and self.rate == 0
        return bool(self.apart) and not unresolved


def _is_holiday(day: dt.date, patron: str | None) -> bool:
    return f"{day:%m-%d}" == patron or load_national_holidays().is_holiday(day)


def _day_rate(
    band: SupplementBand, rate: Decimal, day: dt.date, terms: HourlyTerms
) -> Decimal:
    """Return the rate of ``band`` on the worker's calendar day.

    Returns:
        Zero on a day without premium, the rate of a Sunday, of a holiday on
        another weekday or of the eve of either when the band has one, else
        ``rate``.
    """
    if f"{day:%m-%d}" in band.no_premium_days:
        return Decimal(0)
    patron = terms.patron_saint_day
    if (
        band.ordinary_sunday_rate is not None
        and day.weekday() == _SUNDAY
        and not terms.sunday_is_rest_day
        and not _is_holiday(day, patron)
    ):
        return band.ordinary_sunday_rate
    if day.weekday() == _SUNDAY and band.sunday_rate is not None:
        return band.sunday_rate
    if (
        band.holiday_rate is not None
        and day.weekday() != _SUNDAY
        and _is_holiday(day, patron)
    ):
        return band.holiday_rate
    if band.eve_rate is not None:
        after = day + timedelta(days=1)
        if after.weekday() == _SUNDAY or _is_holiday(after, patron):
            return band.eve_rate
    return rate


def resolve_supplement(event: SupplementEvent, terms: HourlyTerms) -> SupplementPay:
    """Return the CCNL supplement of an event without ``supplement_amount``.

    The event is rejected (``reject_underived``) when the shift kind or the
    roles a band needs are not stated, only the turns of a band paid by the
    hour are, the CCNL has no band of the work for the worker or the hourly
    base cannot be derived.

    Returns:
        The supplement and what it is computed from.

    """
    feature = _FEATURES[type(event)]
    field = f"{type(event).__name__}.supplement_amount"
    day = event.event_date
    work = work_of(event)
    if work is None:
        unstated = Unstated("ShiftWorkEvent.kind", "ShiftWorkEvent.kind is not stated")
        reject_underived(field, feature, day, unstated)
    found = band_for(terms, work, day, getattr(event, "service", None))
    if isinstance(found, str | Unstated):
        reject_underived(field, feature, day, found)
    band, rate = found[0], _day_rate(*found, day, terms)
    _check_max_hours(event, band, feature)
    rate = _periodic_rate(event, band, rate, field, feature)
    if band.per_shift:
        amount, turns = shift_pay(event, band, rate, terms, (field, feature))
        return SupplementPay(amount, band, rate, turns, None)
    if band.per_day:
        amount, daily = day_pay(event, band, rate, terms, (field, feature))
        hours = event.hours or Decimal(0)
        return SupplementPay(amount, band, rate, hours, None, daily)
    if event.hours is None:
        name = f"{type(event).__name__}.hours"
        reject_underived(
            field, feature, day, Unstated(name, "the band pays the hour, not the turn")
        )
    base = band_base(event, field, feature, band, terms)
    premium = event.hours * rate
    # Divide last: a repeating hourly rate can otherwise lose an exact half cent.
    amount = premium if base is None else premium * base.monthly / base.divisor
    return SupplementPay(
        money(amount),
        band,
        rate,
        event.hours,
        base,
    )


def _check_max_hours(
    event: SupplementEvent, band: SupplementBand, feature: str
) -> None:
    if band.max_hours is None or event.hours is None or event.hours <= band.max_hours:
        return
    msg = f"{event.hours} ordinary hours exceed the band limit of {band.max_hours}"
    raise InvalidInputError(
        msg,
        field=f"{type(event).__name__}.hours",
        feature=feature,
        remediation=(
            "State eligible ordinary hours and excess hours as separate events."
        ),
    )


def _periodic_rate(
    event: SupplementEvent,
    band: SupplementBand,
    rate: Decimal,
    field: str,
    feature: str,
) -> Decimal:
    if not band.excludes_periodic_shift or not isinstance(event, HolidayWorkEvent):
        return rate
    if event.in_periodic_shift is None:
        reject_underived(
            field,
            feature,
            event.event_date,
            Unstated(
                "HolidayWorkEvent.in_periodic_shift",
                "whether the worker is a turnista is not stated",
            ),
        )
    return (band.periodic_shift_rate or Decimal(0)) if event.in_periodic_shift else rate


def supplement_decision(
    event: SupplementEvent, pay: SupplementPay, terms: HourlyTerms
) -> CalculationDecision:
    """Return the decision of a supplement derived from the CCNL band.

    Returns:
        A decision of the event's capability citing the band, provisional
        when the hours themselves may be due apart.
    """
    band = pay.band
    provenance = band.provenance
    return CalculationDecision(
        capability=_FEATURES[type(event)],
        status=(
            CalculationStatus.FINAL if pay.posted else CalculationStatus.PROVISIONAL
        ),
        reason_code=SUPPLEMENT_APPLIED,
        rule=supplement_rule(terms, band),
        rule_version=terms.version,
        inputs={
            "work": band.work.value,
            "band_code": band.code,
            "band_supplement": pay.rate,
            "fixed_per_hour": str(band.fixed_per_hour).lower(),
            **({"per_shift": "true"} if band.per_shift else {}),
            **(
                {"shift_divisor": Decimal(band.shift_divisor)}
                if band.shift_divisor
                else {}
            ),
            "hours": pay.hours,
            **({} if pay.daily is None else pay.daily.inputs(terms)),
            **({} if pay.base is None else pay.base.inputs()),
            **(
                {}
                if pay.base is None
                else {"hourly_base_rule": terms.rule_of(BASE_PATH)}
            ),
            "hours_paid_apart": _PAID_APART[band.paid_apart],
            **({"hours_amount": pay.apart} if pay.apart else {}),
            **(
                {"in_periodic_shift": "yes" if event.in_periodic_shift else "no"}
                if band.excludes_periodic_shift and isinstance(event, HolidayWorkEvent)
                else {}
            ),
        },
        source=provenance.location,
        amount=pay.amount,
    )


def supplement_issue(
    event: SupplementEvent, pay: SupplementPay
) -> CalculationIssue | None:
    """Return the issue of a band whose hours the engine does not post.

    Returns:
        ``supplement_hours_not_posted`` when the CCNL pays the hours apart
        or does not settle it, else ``None``.
    """
    paid_apart = pay.band.paid_apart
    if pay.band.excludes_periodic_shift and pay.rate == 0 and paid_apart is False:
        return None
    if pay.posted:
        return None
    day = event.event_date.isoformat()
    base = "" if pay.base is None else f" (hourly base {pay.base.rate:.4f})"
    hours = f"the {pay.hours} hours worked on {day}{base}"
    why = (
        f"the CCNL band {pay.band.code} pays {hours} on top of the monthly pay"
        if paid_apart
        else f"the CCNL text of band {pay.band.code} does not settle whether "
        f"{hours} are paid on top of the monthly pay"
    )
    message = f"{why}; the engine posts the supplement only, not those hours"
    return CalculationIssue(
        HOURS_NOT_POSTED,
        message,
        CalculationStatus.PROVISIONAL,
        capability=_FEATURES[type(event)],
        cause=IssueCause.RULE,
    )
