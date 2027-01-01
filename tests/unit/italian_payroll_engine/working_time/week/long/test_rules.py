"""The overtime bands of a longer normal week in place of the CCNL's."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.week.long.rules import long_week_bands
from italian_payroll_engine.working_time.week.rules import with_week_divisor
from tests.unit.italian_payroll_engine.builders import _series

_OPERAIO = (WorkerCategory.OPERAIO,)
_IMPIEGATO = (WorkerCategory.IMPIEGATO,)


def _band(
    code: str, kind: WorkKind, categories: tuple[WorkerCategory, ...] = ()
) -> OvertimeBand:
    return OvertimeBand(
        code=code,
        description=code,
        kind=TimeSupplementKind.PERCENTAGE,
        rate=TimeSeries.model_validate(_series("0.27")),
        applies_to_kinds=(kind,),
        categories=categories,
    )


def test_a_band_of_a_shared_kind_and_category_is_replaced() -> None:
    """Weekday operai and night of all go; the impiegati and holiday stay."""
    weekday_op = _band("OT_A", WorkKind.WEEKDAY, _OPERAIO)
    weekday_imp = _band("OT_B", WorkKind.WEEKDAY, _IMPIEGATO)
    night_all = _band("OT_C", WorkKind.NIGHT)
    holiday_op = _band("OT_D", WorkKind.HOLIDAY, _OPERAIO)
    long_op = _band("OT_L1", WorkKind.WEEKDAY, _OPERAIO)
    long_night = _band("OT_L2", WorkKind.NIGHT, _IMPIEGATO)

    bands = long_week_bands(
        (weekday_op, weekday_imp, night_all, holiday_op), (long_op, long_night)
    )

    assert bands == (weekday_imp, holiday_op, long_op, long_night)


def test_a_long_week_band_of_every_category_replaces_each() -> None:
    """A band of no category meets the operai band of its kind."""
    weekday_op = _band("OT_A", WorkKind.WEEKDAY, _OPERAIO)
    long_all = _band("OT_L", WorkKind.WEEKDAY)

    assert long_week_bands((weekday_op,), (long_all,)) == (long_all,)


def test_no_long_week_bands_keep_the_bands() -> None:
    """Nothing to replace."""
    weekday_op = _band("OT_A", WorkKind.WEEKDAY, _OPERAIO)

    assert long_week_bands((weekday_op,), ()) == (weekday_op,)


def _codes(ccnl_id: str, hours: int) -> set[str]:
    ccnl = with_week_divisor(load_ccnl(ccnl_id), WeeklyHours(Decimal(hours)))
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    return {b.code for b in supplements.overtime_bands}


def test_the_laterizi_discontinuous_week_takes_the_art_68_bands() -> None:
    """A week with a pay share: the operai weekday bands of art. 68."""
    codes = _codes("laterizi-industria-f021", 50)

    assert {"OT_DISCONTINUO_FINO_60", "OT_DISCONTINUO_OLTRE_60"} <= codes
    assert not {"OT_DIURNO_OP", "OT_DIURNO_OP_OLTRE_48"} & codes
    assert "OT_NOTTURNO_OP_OLTRE_48" in codes


def test_a_week_without_a_pay_share_keeps_the_bands() -> None:
    """Commercio's 45-hour week changes the divisor alone."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None

    assert _codes("commercio-confcommercio", 45) == {
        b.code for b in supplements.overtime_bands
    }
