"""The plain pay elected under art. 61 enters TFR in its work month."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import NightShiftEvent
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.tfr.rules import TfrShare, tfr_share

_ASSIV = load_ccnl("vigilanza-privata-assiv")
_OTHER = load_ccnl("metalmeccanico-federmeccanica")


@pytest.mark.parametrize(
    "kind", [OvertimeKind.SUPPLEMENTARY, OvertimeKind.SUPPLEMENTARY_NIGHT]
)
def test_plain_hours_included(kind: OvertimeKind) -> None:
    """Both supplementary kinds enter independently of non-occasional status."""
    event = OvertimeEvent(
        date(2026, 4, 8), Decimal(2), kind=kind, multiplier=Decimal("1.00")
    )
    assert tfr_share(_ASSIV, event, Decimal("16.98"), None) == TfrShare(
        included=Decimal("16.98")
    )
    assert tfr_share(_OTHER, event, Decimal("16.98"), None) != TfrShare(
        included=Decimal("16.98")
    )


def test_missing_work_rules_and_other_event_stay_outside_exception() -> None:
    """The exception requires an actual supplementary event and the clause."""
    plain = OvertimeEvent(
        date(2026, 4, 8),
        Decimal(2),
        kind=OvertimeKind.SUPPLEMENTARY,
        multiplier=Decimal("1.00"),
    )
    without = _ASSIV.model_copy(update={"work_rules": None})
    assert tfr_share(without, plain, Decimal("16.98"), None) != TfrShare(
        included=Decimal("16.98")
    )
    assert tfr_share(
        _ASSIV,
        NightShiftEvent(date(2026, 4, 8), Decimal(2)),
        Decimal("16.98"),
        None,
    ) != TfrShare(included=Decimal("16.98"))


def test_immediate_and_overtime_do_not_use_deferred_exception() -> None:
    """An immediate 38% event or unrelated overtime retains its own TFR rule."""
    for kind, multiplier in (
        (OvertimeKind.SUPPLEMENTARY, None),
        (OvertimeKind.WEEKDAY, Decimal("1.00")),
    ):
        event = OvertimeEvent(
            date(2026, 4, 8), Decimal(2), kind=kind, multiplier=multiplier
        )
        assert tfr_share(_ASSIV, event, Decimal("16.98"), None) != TfrShare(
            included=Decimal("16.98")
        )
