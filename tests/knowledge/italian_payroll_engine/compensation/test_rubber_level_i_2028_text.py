"""2025 renewal Art. 4 par. C, PDF p. 26, five I positions move to H.

Signed December 2028 minima: I EUR 1,722.57 and H EUR 1,916.08,
EUR 193.51 more for each named position from 1 December, not 1 November
(when I was EUR 1,710.59).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.role.rules import with_role_transitions
from italian_payroll_engine.compensation.entry.transition.rules import (
    transitioned_level,
)
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("role", "month", "minimum"),
    [
        ("produzione_lavori_preparazione", 12, "1916.08"),
        ("produzione_aiuto_esecutivo", 12, "1916.08"),
        ("funzioni_integrate_lavori_non_produttivi", 12, "1916.08"),
        ("funzioni_integrate_documenti", 12, "1916.08"),
        ("funzioni_integrate_archivio", 12, "1916.08"),
        ("produzione_lavori_preparazione", 11, "1710.59"),
        (None, 12, "1722.57"),
    ],
    ids=[
        "preparation",
        "assistant",
        "non-production",
        "documents",
        "archive",
        "before-cutoff",
        "other-job",
    ],
)
def test_only_five_named_i_positions_advance_in_december(
    role: str | None, month: int, minimum: str
) -> None:
    """The signed cutoff and listed job both decide the minimum."""
    worker = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        roles=frozenset({role}) if role else frozenset(),
        seniority=SeniorityFact.since(
            date(2028, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    day = date(2028, month, 1)
    ccnl = with_role_transitions(
        load_ccnl("gomma-plastica-federazione-gomma-plastica"), worker, day
    )
    level = transitioned_level(ccnl, ccnl.level_by_code("I"), Permanent(), day, None)
    assert level.base_salary.value_at(day) == Decimal(minimum)
