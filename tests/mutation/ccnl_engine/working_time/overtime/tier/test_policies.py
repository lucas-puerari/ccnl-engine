"""Notice of the 50% past two Saturday hours, repair and maintenance excepted."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.event.facade import OvertimeEvent, OvertimeKind
from ccnl_engine.working_time.overtime.models import CCNLOvertimeBands
from ccnl_engine.working_time.overtime.policies import resolve_overtime_rate
from ccnl_engine.working_time.overtime.tier.policies import exception_notices
from tests.mutation.ccnl_engine.variable_pay.travel.test_handlers import _run

_BANDS = CCNLOvertimeBands.of(load_ccnl("metalmeccanico-federmeccanica"), 2026)
_EVENT = OvertimeEvent(
    date(2026, 3, 7), Decimal(3), Decimal(10), kind=OvertimeKind.SATURDAY
)


def _notices(
    event: OvertimeEvent, bands: CCNLOvertimeBands = _BANDS
) -> tuple[CalculationIssue, ...]:
    return exception_notices(event, resolve_overtime_rate(event, bands))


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
