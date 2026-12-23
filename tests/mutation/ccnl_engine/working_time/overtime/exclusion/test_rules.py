"""Overtime a CCNL pays to everybody but a role: Metalmeccanico artigianato art. 22.

Level 1 takes 25% on a weekday; the workers with "funzioni direttive" take
nothing.  At EUR 10 an hour, four hours are 50.00 or 0.00.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.events import OvertimeEvent, OvertimeKind
from ccnl_engine.working_time.overtime.exclusion.rules import (
    role_exclusion_notices,
    role_exclusions,
)
from ccnl_engine.working_time.overtime.models import CCNLOvertimeBands
from ccnl_engine.working_time.overtime.policies import resolve_overtime_rate

if TYPE_CHECKING:
    from ccnl_engine.working_time.models import OvertimeBand

_CCNL = load_ccnl("metalmeccanico-artigianato")
_DAY = date(2026, 3, 12)
_WEEKDAY = OvertimeEvent(_DAY, Decimal(4), Decimal(10))


def _bands(roles: frozenset[str] | None, level: str = "1") -> CCNLOvertimeBands:
    return CCNLOvertimeBands.of(_CCNL, 2026, level, roles=roles)


def test_unstated_roles_pay_the_overtime_with_a_notice() -> None:
    """The 25% is paid and the notice names the role, the band and the fact."""
    bands = _bands(None)
    rate = resolve_overtime_rate(_WEEKDAY, bands)
    assert rate.multiplier == Decimal("1.25")
    (notice,) = role_exclusion_notices(_WEEKDAY, rate, bands)
    assert rate.band is not None
    assert rate.band.provenance is not None
    assert notice.code == "overtime_role_exclusion_unknown"
    assert notice.message == (
        "overtime on 2026-03-12 paid at 1.25 (OT_DIURNO), as that of a worker "
        "without the role funzioni_direttive, to which the CCNL pays none; state "
        "Employment.roles (an empty set for none)"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.source == rate.band.provenance.location
    assert notice.fact == "roles"
    assert notice.capability == "overtime"
    assert not notice.blocks


@pytest.mark.parametrize(
    ("roles", "level", "event"),
    [
        (frozenset(), "1", _WEEKDAY),
        (frozenset({"funzioni_direttive"}), "1", _WEEKDAY),
        (None, "2", _WEEKDAY),
        (None, "1", OvertimeEvent(_DAY, Decimal(4), Decimal(10), Decimal("1.25"))),
        (
            None,
            "1",
            OvertimeEvent(
                _DAY,
                Decimal(4),
                Decimal(10),
                Decimal(2),
                kind=OvertimeKind.SUPPLEMENTARY,
            ),
        ),
    ],
    ids=["no-role", "role", "other-level", "caller-multiplier", "other-kind"],
)
def test_no_notice_when_nothing_is_unknown(
    roles: frozenset[str] | None, level: str, event: OvertimeEvent
) -> None:
    """The roles, the level or the caller settle what is paid."""
    bands = _bands(roles, level)
    rate = resolve_overtime_rate(event, bands)
    assert role_exclusion_notices(event, rate, bands) == ()


def test_a_kind_the_role_is_not_left_out_of_gives_no_notice() -> None:
    """Only the kinds of the bands of the role are doubtful."""
    bands = _bands(None)
    rate = resolve_overtime_rate(_WEEKDAY, bands)
    other = OvertimeEvent(
        _DAY, Decimal(4), Decimal(10), kind=OvertimeKind.SUPPLEMENTARY
    )
    assert role_exclusion_notices(other, rate, bands) == ()


def test_a_notice_without_provenance_has_no_source() -> None:
    """A band without provenance is cited by its code alone."""
    bands = _bands(None)
    rate = resolve_overtime_rate(_WEEKDAY, bands)
    assert rate.band is not None
    bare = replace(rate, band=rate.band.model_copy(update={"provenance": None}))
    (notice,) = role_exclusion_notices(_WEEKDAY, bare, bands)
    assert notice.source is None


def test_only_a_band_that_pays_the_role_nothing_is_an_exclusion() -> None:
    """A rate, a paid hour or no role: the band pays someone something."""
    nothing = next(b for b in _every() if b.code == "OT_DIRETTIVI_DIURNO")
    general = next(b for b in _every() if b.code == "OT_DIURNO")
    hour = nothing.model_copy(update={"hour_paid": True})
    premium = nothing.model_copy(update={"rate": general.rate})
    anyone = nothing.model_copy(update={"role": None})
    assert role_exclusions((hour, premium, anyone, nothing)) == (nothing,)


def _every() -> tuple[OvertimeBand, ...]:
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    return tuple(rules.time_supplements.overtime_bands)
