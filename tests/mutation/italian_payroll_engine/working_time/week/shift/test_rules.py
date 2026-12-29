"""The hour of who rotates: 1/156 in the week of the third shift, else 1/173."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.week.shift.rules import (
    SHIFT_WEEK_UNKNOWN,
    shift_week_notices,
    shift_week_terms,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.results import TimeWorkEvent

_DAY = date(2026, 3, 10)
_TEN = Decimal(10)


def _terms(ccnl_id: str = "comunicazione-artigianato-confartigianato") -> HourlyTerms:
    return HourlyTerms(ccnl=load_ccnl(ccnl_id), level_code="4", ruleset=ccnl_id)


def _divisor(terms: HourlyTerms) -> Decimal | None:
    assert terms.ccnl is not None
    period = terms.ccnl.parameters.hourly_divisor.period_at(_DAY)
    assert period is not None
    return period.value


@pytest.mark.parametrize(("third", "divisor"), [(True, 156), (False, 173), (None, 173)])
def test_the_divisor_of_the_week_stated(third: bool | None, divisor: int) -> None:
    """The month over 156 in that week alone, with the clause as its source."""
    terms = _terms()
    event = OvertimeEvent(_DAY, _TEN, third_shift_week=third)

    found = shift_week_terms(event, terms)

    assert _divisor(found) == Decimal(divisor)
    assert _divisor(terms) == Decimal(173)
    assert (found is terms) is not (third is True)


@pytest.mark.parametrize(
    ("event", "field", "feature"),
    [
        (
            OvertimeEvent(_DAY, _TEN, third_shift_week=True),
            "OvertimeEvent.third_shift_week",
            "overtime",
        ),
        (
            HolidayWorkEvent(_DAY, hours=_TEN, third_shift_week=True),
            "HolidayWorkEvent.third_shift_week",
            "holiday_work",
        ),
        (
            NightShiftEvent(_DAY, hours=_TEN, third_shift_week=True),
            "NightShiftEvent.third_shift_week",
            "night_work",
        ),
    ],
)
def test_a_ccnl_without_such_a_week_refuses_it(
    event: TimeWorkEvent, field: str, feature: str
) -> None:
    """The Acconciatura has one hour: the fact is an error, not ignored."""
    with pytest.raises(InvalidInputError) as raised:
        shift_week_terms(event, _terms("acconciatura-estetica-confartigianato"))

    assert (raised.value.field, raised.value.feature) == (field, feature)
    assert str(raised.value) == (
        "third_shift_week is True, but the CCNL "
        "(acconciatura-estetica-confartigianato) sets no hour of its own for the "
        "week of a shift"
    )


@pytest.mark.parametrize(
    ("event", "feature"),
    [
        (OvertimeEvent(_DAY, _TEN), "overtime"),
        (OvertimeEvent(_DAY, _TEN, in_periodic_shift=True), "overtime"),
        (HolidayWorkEvent(_DAY, hours=_TEN), "holiday_work"),
        (NightShiftEvent(_DAY, hours=_TEN), "night_work"),
    ],
)
def test_the_week_not_stated_is_asked(event: TimeWorkEvent, feature: str) -> None:
    """A notice that names the field, and does not block."""
    (notice,) = shift_week_notices(event, _terms())

    name = type(event).__name__
    assert notice.code == SHIFT_WEEK_UNKNOWN == "third_shift_week_unknown"
    assert notice.message == (
        f"{name} on 2026-03-10 paid on the month over 173: a worker who rotates has "
        "the month over 156 in the week of the third shift; state "
        f"{name}.third_shift_week"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert (notice.fact, notice.capability) == ("third_shift_week", feature)
    assert notice.source is not None
    assert not notice.blocks


@pytest.mark.parametrize(
    "event",
    [
        OvertimeEvent(_DAY, _TEN, third_shift_week=False),
        OvertimeEvent(_DAY, _TEN, in_periodic_shift=False),
        OvertimeEvent(_DAY, _TEN, banked=True),
        OvertimeEvent(_DAY, _TEN, hourly_rate=Decimal(12)),
        HolidayWorkEvent(_DAY, supplement_amount=Decimal(20)),
        ShiftWorkEvent(_DAY, hours=_TEN, kind=ShiftKind.NIGHT),
        AbsenceEvent(_DAY, _TEN),
        OvertimeEvent(date(2020, 3, 10), _TEN),
    ],
    ids=[
        "another-week",
        "no-turnista",
        "banked",
        "own-rate",
        "own-amount",
        "the-shift-itself",
        "absence",
        "no-divisor-that-day",
    ],
)
def test_nothing_is_asked(event: TimeWorkEvent) -> None:
    """The week is stated, or it does not change the pay."""
    assert shift_week_notices(event, _terms()) == ()


def test_who_is_always_on_the_third_shift_is_not_asked() -> None:
    """The hour is already over 156; and a CCNL with one hour asks nothing."""
    event = OvertimeEvent(_DAY, _TEN)
    always = shift_week_terms(
        OvertimeEvent(_DAY, _TEN, third_shift_week=True), _terms()
    )

    assert shift_week_notices(event, always) == ()
    other = _terms("acconciatura-estetica-confartigianato")
    assert shift_week_notices(event, other) == ()
    assert shift_week_notices(event, HourlyTerms()) == ()


@pytest.mark.parametrize(
    ("third", "paid", "codes"),
    [
        (True, "168.10", ["overtime_tier_exception_not_checked"]),
        (
            None,
            "151.58",
            ["overtime_tier_exception_not_checked", "third_shift_week_unknown"],
        ),
    ],
    ids=["third-shift", "not-stated"],
)
def test_the_run_pays_the_week_and_keeps_its_other_notices(
    third: bool | None, paid: str, codes: list[str]
) -> None:
    """Ten hours at night, level 4: 1,808.56 over 156 or 173, at 1.45."""
    event = OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.NIGHT, third_shift_week=third)

    result = artisan(event)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(paid)]
    assert [i.code for i in result.issues if i.capability == "overtime"] == codes
