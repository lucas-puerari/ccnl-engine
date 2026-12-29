"""Overtime a CCNL pays to everybody but a role: DMO art. 129.

Level I takes 15% on a weekday; the managers of a firm or of a department take
nothing.  At EUR 10 an hour, four hours are 46.00 or 0.00.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.exclusion.rules import (
    role_exclusion_notices,
    role_exclusions,
)
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.models import OvertimeBand

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = load_ccnl("dmo-federdistribuzione")
_DAY = date(2026, 3, 12)
_WEEKDAY = OvertimeEvent(_DAY, Decimal(4), Decimal(10))


def _bands(roles: frozenset[str] | None, level: str = "I") -> CCNLOvertimeBands:
    return CCNLOvertimeBands.of(_CCNL, 2026, level, roles=roles)


def test_unstated_roles_pay_the_overtime_with_a_notice() -> None:
    """The 15% is paid and the notice names the role, the band and the fact."""
    bands = _bands(None)
    rate = resolve_overtime_rate(_WEEKDAY, bands)
    assert rate.multiplier == Decimal("1.15")
    (notice,) = role_exclusion_notices(_WEEKDAY, rate, bands)
    assert rate.band is not None
    assert rate.band.provenance is not None
    assert notice.code == "overtime_role_exclusion_unknown"
    assert notice.message == (
        "overtime on 2026-03-12 paid at 1.15 (OT_DIURNO), as that of a worker "
        "without the role preposto_direzione, to which the CCNL pays less; state "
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
        (frozenset(), "I", _WEEKDAY),
        (frozenset({"preposto_direzione"}), "I", _WEEKDAY),
        (None, "III", _WEEKDAY),
        (None, "I", OvertimeEvent(_DAY, Decimal(4), Decimal(10), Decimal("1.25"))),
        (
            None,
            "I",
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


def test_a_notice_without_provenance_has_no_source() -> None:
    """A band without provenance is cited by its code alone."""
    bands = _bands(None)
    rate = resolve_overtime_rate(_WEEKDAY, bands)
    assert rate.band is not None
    bare = replace(rate, band=rate.band.model_copy(update={"provenance": None}))
    (notice,) = role_exclusion_notices(_WEEKDAY, bare, bands)
    assert notice.source is None


def test_only_a_band_without_the_hour_of_a_role_is_an_exclusion() -> None:
    """The premium alone is less than the hour; a paid hour or no role is not."""
    nothing = next(b for b in _every() if b.code == "OT_DIURNO_PREPOSTI")
    general = next(b for b in _every() if b.code == "OT_DIURNO")
    hour = nothing.model_copy(update={"hour_paid": True})
    premium = nothing.model_copy(update={"rate": general.rate})
    anyone = nothing.model_copy(update={"role": None})
    assert role_exclusions((hour, premium, anyone, nothing)) == (premium, nothing)


def _every() -> tuple[OvertimeBand, ...]:
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    return tuple(rules.time_supplements.overtime_bands)


@pytest.mark.parametrize(
    ("kind", "notices"),
    [
        (OvertimeKind.SATURDAY, 1),
        (OvertimeKind.SUNDAY, 1),
        (OvertimeKind.HOLIDAY, 0),
    ],
    ids=["saturday-as-weekday", "sunday-premium-alone", "holiday-like-the-others"],
)
def test_the_notice_follows_the_band_applied(kind: OvertimeKind, notices: int) -> None:
    """DMO has no Saturday band: the weekday one pays it, and is doubtful."""
    bands, asked = _bands(frozenset(), "II"), _bands(None, "II")
    event = OvertimeEvent(_DAY, Decimal(4), Decimal(10), kind=kind)
    rate = resolve_overtime_rate(event, asked)
    assert len(role_exclusion_notices(event, rate, asked)) == notices
    assert role_exclusion_notices(event, rate, bands) == ()


def test_a_kind_with_a_band_of_its_own_is_not_that_of_the_role() -> None:
    """A band of two kinds pays the Sunday; the role is out of the weekday only."""
    bands = _bands(None)
    rate = resolve_overtime_rate(_WEEKDAY, bands)
    assert rate.band is not None
    both = rate.band.model_copy(update={"applies_to_kinds": ("weekday", "sunday")})
    weekday = next(b for b in _every() if b.code == "OT_DIURNO_PREPOSTI")
    sunday = OvertimeEvent(_DAY, Decimal(4), Decimal(10), kind=OvertimeKind.SUNDAY)
    only = weekday.model_copy(update={"applies_to_kinds": ("weekday",)})
    asked = replace(bands, unstated_exclusions=(only,))
    assert role_exclusion_notices(sunday, replace(rate, band=both), asked) == ()


@pytest.mark.parametrize(
    ("of_role", "of_role_hours", "of_sector", "kept"),
    [
        ((), None, ("agenti_immobiliari",), False),
        ((), None, (), True),
        ((), 48, ("agenti_immobiliari",), True),
        (("agenti_immobiliari",), None, ("agenti_immobiliari",), True),
    ],
    ids=["replaced", "no-sub-sector", "other-threshold", "role-in-the-sub-sector"],
)
def test_a_band_of_the_sub_sector_replaces_that_of_the_role(
    of_role: tuple[str, ...],
    of_role_hours: int | None,
    of_sector: tuple[str, ...],
    *,
    kept: bool,
) -> None:
    """Commercio, FIMAA art. 8: the agreement names no exception for managers."""
    nothing = next(b for b in _every() if b.code == "OT_DIURNO_PREPOSTI")
    general = next(b for b in _every() if b.code == "OT_DIURNO")
    kinds = {"applies_to_kinds": general.applies_to_kinds}
    role = nothing.model_copy(
        update={
            **kinds,
            "subsectors": of_role,
            "hour_threshold_per_week": of_role_hours,
        }
    )
    sector = general.model_copy(update={"subsectors": of_sector})
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    supplements = rules.time_supplements.model_copy(
        update={"overtime_bands": (sector, role)}
    )
    ccnl = _CCNL.model_copy(
        update={
            "work_rules": rules.model_copy(update={"time_supplements": supplements})
        }
    )
    held = CCNLOvertimeBands.of(
        ccnl, 2026, "I", roles=frozenset({"preposto_direzione"})
    )
    unstated = CCNLOvertimeBands.of(ccnl, 2026, "I", roles=None)

    assert (role in held.bands) is kept
    assert unstated.unstated_exclusions == ((role,) if kept else ())
