"""What the results of a year say about the payments of the call.

A Commercio 4th-level impiegato hired on 1 January 2026: fourteen payments.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.assurance.models import (
    BlockerCode,
    CoverageStatus,
    EvidenceStatus,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.year.results import (
        CompetenceYearResult,
    )


def _competence(limit: int | None = None, **changes: object) -> CompetenceYearResult:
    return calculate_competence_year(
        replace(year(commercio_l4()), **changes),  # type: ignore[arg-type]
        repo=bundled_repository(),
        resolver=bundled_policies(),
        limit=limit,
    )


def test_a_year_of_no_payment_is_never_payable() -> None:
    """Nothing computed: nothing covered, no rule read."""
    nothing = _competence(limit=0)

    assurance = nothing.assurance

    assert assurance.coverage is CoverageStatus.INCOMPLETE
    assert assurance.evidence is EvidenceStatus.MISSING
    assert [b.code for b in assurance.blockers] == [BlockerCode.RULE_SOURCE_WEAK]
    assert nothing.is_payable is False
    assert nothing.rulesets == ()


def test_a_year_of_no_payment_settles_nothing() -> None:
    """No payment, no conguaglio."""
    assert _competence(limit=0).conguagli == ()
