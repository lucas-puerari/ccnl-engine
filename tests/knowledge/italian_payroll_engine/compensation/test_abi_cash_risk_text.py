"""Signed ABI art. 53, PDF p. 133 and annex 5, PDF pp. 300-301."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("grade", "profile", "locality", "expected"),
    [
        ("3A1", "a", "busy", "126.62"),
        ("3A1", "a", "other", "94.95"),
        ("QD3", "b", "busy", "0"),
        ("QD2", "g", "other", "36.38"),
        ("1e2A", "h", "other", "27.23"),
    ],
)
def test_cash_desk_annex_profiles(
    grade: str, profile: str, locality: str, expected: str
) -> None:
    """Annex 5 pp. 300-301: employer certifies function and locality.

    Continuous cash handling at a busy 3A1 desk a pays EUR 126.62,
    other centres EUR 94.95; QD3 is excluded from window profile b.
    """
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code=grade)
    desk = commercio_run(
        ccnl_id="bancari-abi",
        level_code=grade,
        roles=frozenset({f"cash_{profile}_{locality}"}),
    )
    assert desk.period_gross - ordinary.period_gross == Decimal(expected)


@pytest.mark.parametrize(
    ("hours", "expected"), [("over5", "151.94"), ("over6", "169.67")]
)
def test_long_teller_shift_raises_monthly_cash_risk(hours: str, expected: str) -> None:
    """Annex 5 p. 301: busy desk a above five hours adds 20%, above six 34%.

    EUR 126.62 x 1.20 = EUR 151.94; x 1.34 = EUR 169.67.
    The employer states average assigned window hours as one role tier.
    """
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    desk = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=frozenset({f"cash_a_busy_{hours}"}),
    )
    assert desk.period_gross - ordinary.period_gross == Decimal(expected)


def test_risk_stops_when_the_cash_assignment_stops() -> None:
    """Art. 53(2) p. 133: after a non-sick, non-ferie month without duty.

    The employer removes the cash_a_busy role: EUR 126.62 ceases.
    The run does not infer a past assignment or the absence's cause.
    """
    assigned = commercio_run(
        ccnl_id="bancari-abi", level_code="3A1", roles=frozenset({"cash_a_busy"})
    )
    unassigned = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    assert assigned.period_gross - unassigned.period_gross == Decimal("126.62")
