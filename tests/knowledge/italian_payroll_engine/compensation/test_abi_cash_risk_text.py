"""Signed ABI art. 53, PDF p. 133 and annex 5, PDF pp. 300-301."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.period.facts.inputs import PeriodFacts
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("grade", "profile", "locality", "expected"),
    [
        ("3A1", "a", "busy", "126.62"),
        ("3A1", "a", "other", "94.95"),
        ("QD3", "b", "busy", "0"),
        ("QD2", "g", "other", "36.38"),
        ("1e2A", "h", "busy", "36.38"),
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
    ("hours", "expected"), [("over5", "151.94"), ("over6", "173.22")]
)
def test_long_teller_shift_raises_monthly_cash_risk(hours: str, expected: str) -> None:
    """A certified 20% ceiling and a further 14% above six hours.

    EUR 126.62 x 1.20 = EUR 151.94; x 1.20 x 1.14 = EUR 173.22.
    """
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    desk = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=frozenset({f"cash_a_busy_{hours}"}),
    )
    assert desk.period_gross - ordinary.period_gross == Decimal(expected)


@pytest.mark.parametrize(
    ("profile", "busy", "other", "long_busy", "long_other"),
    [
        ("a", "126.62", "94.95", "173.22", "129.89"),
        ("b", "126.62", "94.95", "173.22", "129.89"),
        ("c", "90.24", "67.67", "123.45", "92.57"),
        ("d", "64.21", "48.11", None, None),
        ("e", "62.52", "46.85", "85.53", "64.09"),
        ("f", "55.06", "41.31", None, None),
        ("g", "48.60", "36.38", None, None),
    ],
)
def test_unified_area_requires_certified_cash_duties(
    profile: str, busy: str, other: str, long_busy: str | None, long_other: str | None
) -> None:
    """Pay Annex 5 table rates, and 1.368 times base after six hours."""
    for suffix, amount in (
        ("busy", busy),
        ("other", other),
        ("busy_over6", long_busy),
        ("other_over6", long_other),
    ):
        if amount is not None:
            role = f"cash_{profile}_{suffix}"
            ordinary = commercio_run(
                ccnl_id="bancari-abi", level_code="1e2A", roles=frozenset({role})
            )
            desk = commercio_run(
                ccnl_id="bancari-abi",
                level_code="1e2A",
                roles=frozenset({role, "unified_area_cash_duties"}),
            )
            assert desk.period_gross - ordinary.period_gross == Decimal(amount)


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


@pytest.mark.parametrize(
    ("role", "expected"), [("cash_a_busy", "139.28"), ("cash_duty_a_busy", "3.40")]
)
def test_cash_role_uses_certified_desk_hours(role: str, expected: str) -> None:
    """Five and a half hours raise EUR 126.62 by 10%; a daily role also prorates."""
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    desk = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=frozenset({role}),
        facts=PeriodFacts(cash_duty_days=((Decimal("5.5"), Decimal("7.5")),)),
    )
    assert desk.period_gross - ordinary.period_gross == Decimal(expected)
