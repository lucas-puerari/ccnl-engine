"""Notice of the 50% past two Saturday hours, repair and maintenance excepted."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.event.facade import (
    OvertimeEvent,
    OvertimeKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.event_kinds import ShiftKind
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate
from italian_payroll_engine.working_time.overtime.tier.policies import exception_notices
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

_BANDS = CCNLOvertimeBands.of(load_ccnl("metalmeccanico-federmeccanica"), 2026)
_EVENT = OvertimeEvent(
    date(2026, 3, 7), Decimal(3), Decimal(10), kind=OvertimeKind.SATURDAY
)


def _notices(
    event: OvertimeEvent, bands: CCNLOvertimeBands = _BANDS
) -> tuple[CalculationIssue, ...]:
    return exception_notices(event, resolve_overtime_rate(event, bands), bands)


def test_the_tier_paid_names_the_case_left_out() -> None:
    """Three Saturday hours: one at 50%, final, with its source."""
    (band,) = (b for b in _BANDS.bands if b.code == "OT_SABATO_OLTRE_2_ORE")
    assert band.provenance is not None
    assert _notices(_EVENT) == (
        CalculationIssue(
            "overtime_tier_exception_not_checked",
            "overtime on 2026-03-07: 1h paid at 1.50 (OT_SABATO_OLTRE_2_ORE), "
            "which the clause does not pay to: hours needed for repair and "
            "maintenance, or a week not laid out from Monday to Friday; pass an "
            "explicit multiplier in that case",
            CalculationStatus.FINAL,
            source=band.provenance.location,
            capability="overtime",
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )


def test_a_band_without_provenance_has_no_source() -> None:
    """The notice stands without its source."""
    bare = tuple(b.model_copy(update={"provenance": None}) for b in _BANDS.bands)
    (notice,) = _notices(_EVENT, replace(_BANDS, bands=bare))
    assert notice.source is None


def test_no_notice_without_the_tier() -> None:
    """Two hours stay at 25%; a caller multiplier is the caller's."""
    assert _notices(replace(_EVENT, hours=Decimal(2))) == ()
    assert _notices(replace(_EVENT, multiplier=Decimal("1.30"))) == ()


_AGIDAE = CCNLOvertimeBands.of(load_ccnl("scuole-private-agidae"), 2026)


def test_a_band_without_tiers_names_the_case_left_out() -> None:
    """AGIDAE art. 52 c. 7: three hours at 35%, not those of a teacher."""
    event = replace(_EVENT, kind=OvertimeKind.WEEKDAY)
    (notice,) = _notices(event, _AGIDAE)
    assert notice.message == (
        "overtime on 2026-03-07: 3h paid at 1.35 (OT_DIURNO), which the clause "
        "does not pay to: a docente, whose extra hours follow art. 49; pass an "
        "explicit multiplier in that case"
    )
    assert _notices(replace(event, multiplier=Decimal("1.35")), _AGIDAE) == ()


def test_a_band_in_eur_per_hour_has_no_premium_to_name() -> None:
    """Without a percentage there is no rate to except from."""
    event = replace(_EVENT, kind=OvertimeKind.WEEKDAY)
    rate = replace(resolve_overtime_rate(event, _AGIDAE), supplement=None)
    assert exception_notices(event, rate, _AGIDAE) == ()


def test_the_notice_does_not_block_the_run() -> None:
    """3 h x 10: 2 x 12.50 + 15.00 = 40.00, the overtime not blocked."""
    result = _run(_EVENT)
    (paid,) = [i.amount for i in result.pay_items if i.kind == "overtime_earning"]
    assert paid == Decimal("40.00")
    assert [i.code for i in result.issues if i.capability == "overtime"] == [
        "overtime_tier_exception_not_checked"
    ]
    assert "overtime_tier_exception_not_checked" not in {
        b.detail for b in result.blockers
    }


_TERME = CCNLOvertimeBands.of(load_ccnl("aziende-termali-federterme"), 2026, "4")
_OPERAI = replace(
    _TERME, bands=tuple(b for b in _TERME.bands if b.code != "OT_NOTTURNO_IMPIEGATI")
)
_NIGHT = OvertimeEvent(
    date(2026, 3, 10),
    Decimal(2),
    Decimal(10),
    kind=OvertimeKind.NIGHT,
    in_periodic_shift=True,
)


def _shift(hours: int, kind: ShiftKind) -> CCNLOvertimeBands:
    shift = ShiftWorkEvent(date(2026, 3, 10), Decimal(0), Decimal(hours), kind)
    return replace(_OPERAI, day=replace(_OPERAI.day, shifts=(shift,)))


def test_a_turnista_without_the_shift_of_the_day_is_asked_for_it() -> None:
    """Terme row 6 at 1.55, provisional: row 9 pays 1.50 after 8 night hours."""
    (band,) = (b for b in _OPERAI.bands if b.code == "OT_NOTTURNO_TURNISTI")
    assert band.provenance is not None

    assert _notices(_NIGHT, _OPERAI) == (
        CalculationIssue(
            "overtime_night_shift_unknown",
            "overtime on 2026-03-10 paid at 1.55: the CCNL pays it 1.50 "
            "(OT_NOTTURNO_TURNISTI) when it follows a night shift of 8 hours; "
            "state the shift of the day, or of the evening before, with a "
            "ShiftWorkEvent of its hours and kind",
            CalculationStatus.PROVISIONAL,
            source=band.provenance.location,
            capability="overtime",
            cause=IssueCause.CONDITION,
        ),
    )
    bare = replace(
        _OPERAI,
        bands=tuple(b.model_copy(update={"provenance": None}) for b in _OPERAI.bands),
    )
    assert _notices(_NIGHT, bare)[0].source is None


def test_a_total_of_the_shifts_of_the_month_does_not_state_the_shift() -> None:
    """80 night hours on one date are not the shift of the day."""
    assert len(_notices(_NIGHT, _shift(80, ShiftKind.NIGHT))) == 1


def test_no_shift_is_asked_for_when_it_is_known_or_does_not_matter() -> None:
    """A stated shift, a worker not on shifts, a multiplier, another kind."""
    assert not _notices(_NIGHT, _shift(8, ShiftKind.NIGHT))
    assert not _notices(_NIGHT, _shift(8, ShiftKind.DAY))
    assert not _notices(replace(_NIGHT, in_periodic_shift=False), _OPERAI)
    assert not _notices(replace(_NIGHT, multiplier=Decimal("1.55")), _OPERAI)
    assert not _notices(replace(_NIGHT, kind=OvertimeKind.WEEKDAY), _OPERAI)
    # Row 9 is in force from 1 October 2024: without a rate, no notice.
    late = tuple(
        b.model_copy(
            update={"rate": b.rate.model_copy(update={"periods": ()})}
            if b.after_night_shift
            else {}
        )
        for b in _OPERAI.bands
    )
    assert not _notices(_NIGHT, replace(_OPERAI, bands=late))


_PART_TIME = CCNLOvertimeBands.of(load_ccnl("autoscuole-unasca"), 2026)


def _extra(day: date, **fields: object) -> OvertimeEvent:
    event = OvertimeEvent(day, Decimal(2), Decimal(10), kind=OvertimeKind.SUPPLEMENTARY)
    return replace(event, **fields)  # type: ignore[arg-type]


def _placed(
    event: OvertimeEvent, bands: CCNLOvertimeBands = _PART_TIME
) -> tuple[CalculationIssue, ...]:
    return _notices(event, bands.placing((event,), Weekday.SUNDAY))


def test_a_week_begun_in_another_month_asks_for_its_hours() -> None:
    """Wednesday 1 July 2026: the week starts on 29 June."""
    (band,) = (b for b in _PART_TIME.bands if b.code == "OT_SUPPLEMENTARE_PT_2")
    assert band.provenance is not None
    assert _placed(_extra(date(2026, 7, 1))) == (
        CalculationIssue(
            "overtime_supplementary_week_unknown",
            "extra hours on 2026-07-01: the week starts in the month "
            "before, and the premium of the CCNL starts after 1 extra "
            "hours of the week; the hours are counted from those of this run: "
            "state OvertimeEvent.weekly_supplementary_hours_before",
            CalculationStatus.PROVISIONAL,
            source=band.provenance.location,
            fact="weekly_supplementary_hours_before",
            capability="overtime",
            blocks=False,
        ),
    )


def test_a_week_that_asks_nothing() -> None:
    """A week of July, stated hours, a caller multiplier, another kind."""
    first = date(2026, 7, 1)
    assert _placed(_extra(date(2026, 7, 8))) == ()
    assert _placed(_extra(first, weekly_supplementary_hours_before=Decimal(0))) == ()
    assert _placed(_extra(first, multiplier=Decimal("1.18"))) == ()
    assert _placed(_extra(first, kind=OvertimeKind.WEEKDAY)) == ()


def test_a_ccnl_that_pays_every_hour_alike_asks_nothing() -> None:
    """Without the later tier, or before its start, the week does not matter."""
    first = tuple(b for b in _PART_TIME.bands if b.code != "OT_SUPPLEMENTARE_PT_2")
    assert _placed(_extra(date(2026, 7, 1)), replace(_PART_TIME, bands=first)) == ()
    bare = tuple(b.model_copy(update={"provenance": None}) for b in _PART_TIME.bands)
    (notice,) = _placed(_extra(date(2026, 7, 1)), replace(_PART_TIME, bands=bare))
    assert notice.source is None


def test_an_event_past_the_first_hour_asks_nothing() -> None:
    """A second event of 2 July, after one of 1 July that filled the first hour."""
    one, two = _extra(date(2026, 7, 1)), _extra(date(2026, 7, 2))
    bands = _PART_TIME.placing((one, two), Weekday.SUNDAY)
    assert _notices(two, bands) == ()


_QUADRI = CCNLOvertimeBands.of(load_ccnl("energia-petrolio-confindustria"), 2026, "1-3")
_WEEKDAY = OvertimeEvent(date(2026, 3, 12), Decimal(4), Decimal(10))


def test_hours_paid_nothing_off_shifts_ask_for_the_shift_status() -> None:
    """Energia arts. 28 and 55: nothing to a quadro not on shifts."""
    (band,) = (b for b in _QUADRI.bands if b.code == "OT_DIURNO_QUADRI")
    assert band.provenance is not None
    assert _notices(_WEEKDAY, _QUADRI) == (
        CalculationIssue(
            "overtime_shift_status_unknown",
            "overtime on 2026-03-12 paid at 0 (OT_DIURNO_QUADRI), the rate of a "
            "worker not on shifts: the CCNL has another one for a worker on "
            "shifts; state OvertimeEvent.in_periodic_shift",
            CalculationStatus.PROVISIONAL,
            source=band.provenance.location,
            fact="in_periodic_shift",
            capability="overtime",
            blocks=False,
        ),
    )
    bare = tuple(b.model_copy(update={"provenance": None}) for b in _QUADRI.bands)
    (notice,) = _notices(_WEEKDAY, replace(_QUADRI, bands=bare))
    assert notice.source is None


def test_a_night_paid_at_the_column_off_shifts_asks_for_the_status() -> None:
    """Telecomunicazioni art. 30: 50% at night, 40% to a worker on shifts."""
    tlc = CCNLOvertimeBands.of(load_ccnl("telecomunicazioni-asstel"), 2026, "C2")
    night = replace(_WEEKDAY, kind=OvertimeKind.NIGHT)
    (notice,) = _notices(night, tlc)
    assert notice.code == "overtime_shift_status_unknown"
    assert "paid at 1.50 (OT_NOTTURNO)" in notice.message
    assert _notices(_WEEKDAY, tlc) == ()


def test_a_stated_status_or_one_rate_for_all_asks_nothing() -> None:
    """The status, a multiplier, a band for all, no other rate on shifts."""
    assert _notices(replace(_WEEKDAY, in_periodic_shift=False), _QUADRI) == ()
    assert _notices(replace(_WEEKDAY, in_periodic_shift=True), _QUADRI) == ()
    assert _notices(replace(_WEEKDAY, multiplier=Decimal(0)), _QUADRI) == ()
    (own,) = (b for b in _QUADRI.bands if b.code == "OT_DIURNO_QUADRI")
    (shifts,) = (b for b in _QUADRI.bands if b.code == "OT_DIURNO_QUADRI_TURNO")
    everyone = own.model_copy(update={"shift_workers": None})
    assert _notices(_WEEKDAY, replace(_QUADRI, bands=(everyone, shifts))) == ()
    alike = shifts.model_copy(update={"rate": own.rate})
    assert _notices(_WEEKDAY, replace(_QUADRI, bands=(own, alike))) == ()
    elsewhere = shifts.model_copy(update={"applies_to_kinds": (WorkKind.NIGHT,)})
    assert _notices(_WEEKDAY, replace(_QUADRI, bands=(own, elsewhere))) == ()
    unstated = shifts.model_copy(update={"shift_workers": None})
    assert _notices(_WEEKDAY, replace(_QUADRI, bands=(own, unstated))) == ()
    assert len(_notices(_WEEKDAY, replace(_QUADRI, bands=(own, shifts)))) == 1
