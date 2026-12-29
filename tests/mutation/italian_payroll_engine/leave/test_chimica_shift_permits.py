"""Chimica art. 13 A: the ROL and rest days of each shift pattern.

68 hours for the giornalieri and turnisti 2x5 and 2x6 (40 + 20 + 8), 76
for the turnisti 3x5 and 3x6 (40 + 24 + 12), none for the continuous cycle
("turnisti non a ciclo continuo"), whose 28.5 days of art. 8 B 3 hold the ex
festività too; 5 days of ex festività for the others and 2 more for the
semi-continuous turnisti on the night shift.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.leave.permit.models import PermitRules

_DAY = date(2026, 3, 31)


def _permit(bucket: LeaveBucket) -> PermitRules:
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    assert work.leave_rules is not None
    (permit,) = (p for p in work.leave_rules.permits if p.bucket is bucket)
    return permit


@pytest.mark.parametrize(
    ("roles", "rol", "ex_festivita"),
    [
        (frozenset(), "68", "40"),
        (frozenset({"turno_semicontinuo"}), "76", "56"),
        (frozenset({"turno_3x7"}), "0", "0"),
        (frozenset({"turno_2x7"}), "0", "0"),
    ],
)
def test_the_hours_of_each_pattern(
    roles: frozenset[str], rol: str, ex_festivita: str
) -> None:
    """The role picks the hours of art. 13 A."""
    for bucket, hours in (
        (LeaveBucket.ROL, rol),
        (LeaveBucket.EX_FESTIVITA, ex_festivita),
    ):
        assert _permit(bucket).hours_for(50, day=_DAY, roles=roles) == Decimal(hours)


def test_unstated_roles_keep_the_hours_of_the_giornalieri() -> None:
    """Without roles nobody is excluded."""
    assert _permit(LeaveBucket.ROL).hours_for(50, day=_DAY, roles=None) == Decimal(68)
