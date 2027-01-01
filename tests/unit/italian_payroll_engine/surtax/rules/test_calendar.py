"""Contractual calendar entitlements, missing surtax tables and residence."""

from __future__ import annotations

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    Employment,
    InvalidInputError,
)
from italian_payroll_engine.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
    Permanent,
    WorkCalendar,
)
from tests.knowledge.italian_payroll_engine.support import (
    COMMERCIO,
    EMPLOYER,
    ENGINE,
    regular_period,
)

_COMMERCIO_4 = Employment(
    ccnl_id=COMMERCIO, level_code="4", contract_type=Permanent(), roles=frozenset()
)

pytestmark = pytest.mark.legal_scenario


def test_empty_calendar_that_drops_extra_months_is_rejected() -> None:
    """A calendar without the two CCNL extra months must not be accepted.

    Observed on 26 September 2026, before overrides were validated: 12 runs,
    annual gross 21,475.00 instead of 25,077.50, no error.
    """
    override = CalendarOverride(
        calendar=WorkCalendar(year=2026),
        reason=CalendarOverrideReason.PAYMENT_MONTH,
        note="no extra months",
    )
    with pytest.raises(InvalidInputError, match="drops or lowers the thirteenth"):
        ENGINE.calculate_competence_year(
            CompetenceYearPlan(
                year=2026,
                employment=_COMMERCIO_4,
                employer=EMPLOYER,
                calendar_override=override,
            )
        )


@pytest.mark.parametrize(
    ("regione", "comune_belfiore"),
    [
        ("LOM", None),
        ("Lombardia", None),
        ("ER", None),
        ("IT-32", None),
        (None, "F25"),
        ("IT-45", "f257"),
    ],
)
def test_malformed_surtax_codes_are_rejected(
    regione: str | None, comune_belfiore: str | None
) -> None:
    """A malformed code is an input error, not an unknown table."""
    with pytest.raises(InvalidInputError, match=r"regione|comune_belfiore"):
        regular_period(regione=regione, comune_belfiore=comune_belfiore)
