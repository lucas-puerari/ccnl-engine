"""Read missing applicability facts from a period request."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.capability.applicability.services import absent_facts
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.family.inputs import FamilyComposition
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("regione", "comune", "family", "expected"),
    [
        (
            None,
            None,
            None,
            frozenset({
                "facts.regione",
                "facts.comune_belfiore",
                "facts.family_composition",
            }),
        ),
        (None, "A192", FamilyComposition(), frozenset({"facts.regione"})),
        ("IT-88", "A192", FamilyComposition(), frozenset()),
    ],
    ids=["all-defaults", "region-omitted", "all-declared"],
)
def test_only_facts_left_at_none_are_absent(
    regione: str | None,
    comune: str | None,
    family: FamilyComposition | None,
    expected: frozenset[str],
) -> None:
    """An explicit declaration of no dependants is not an omitted family fact."""
    request = PeriodCalculationRequest(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        period_id=PeriodId(2026, 1),
        payment_date=date(2026, 1, 28),
        employer=EmployerProfile(headcount=Headcount(20)),
        regione=regione,
        comune_belfiore=comune,
        family_composition=family,
    )
    assert absent_facts(request) == expected
