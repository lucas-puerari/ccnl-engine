"""Four-hour fine caps with a fine-only derived hour.

Research: 2024 art. 24(1)(c), p. 32 and 2002 art. 48, 2017 collection
p. 33: 36 hours/week. School: 2024 art. 24(1)(c), p. 32 and 2007
art. 51, p. 53: 36 hours/week. At EUR 2,170.13 monthly, research
VI has a cap of 4 * 2170.13 / (36 * 52 / 12) = EUR 55.64.
School collaborator: (1514.59 + 88.80 CIA) * 4 / 156 = EUR 41.11.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.parametrize(
    ("agreement", "level", "cap"),
    [
        pytest.param(
            "enti-ricerca-aran",
            "VI",
            "55.64",
            marks=pytest.mark.census("enti-ricerca-aran"),
        ),
        pytest.param(
            "istruzione-ricerca-aran",
            "COLLABORATORE_SCOLASTICO",
            "41.11",
            marks=pytest.mark.census("istruzione-ricerca-aran"),
        ),
    ],
)
def test_derived_hour_caps_a_fine(agreement: str, level: str, cap: str) -> None:
    """The signed four-hour cap uses 156 monthly hours, never an overtime divisor."""
    result = commercio_run(
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(100)),
        ccnl_id=agreement,
        level_code=level,
        category=(
            WorkerCategory.OPERAIO
            if agreement == "istruzione-ricerca-aran"
            else WorkerCategory.IMPIEGATO
        ),
    )
    decision = next(d for d in result.decisions if d.capability == "disciplinary_fine")
    assert decision.amount == Decimal(cap)
    assert decision.inputs["derived_divisor"] == Decimal(156)
    assert any(i.code == "disciplinary_fine_derived_hour" for i in result.issues)
