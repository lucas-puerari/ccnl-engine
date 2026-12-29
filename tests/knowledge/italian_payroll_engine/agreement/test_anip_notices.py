"""Multiservizi ANIP: one notice per proof the result is missing.

May 2026, level 2: the renewal of 13 June 2025 is not signed by ANIP (its
tranches run from July 2025, May and October 2026), and the July 2025
minimum of the 2021 renewal awaits its IPCA consuntivo.  Two proofs, two
limitations: the accession is asked once, with both decorrenze.
"""

from __future__ import annotations

from datetime import date

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, WorkerCategory


def test_may_2026_asks_once_for_the_accession_and_once_for_the_ipca() -> None:
    """The two signatory notices are one; the IPCA one stays apart."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id="multiservizi-anip",
                level_code="2",
                contract_type=Permanent(),
                category=WorkerCategory("operaio"),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(),
        )
    )

    limitations = {lim.id: lim for lim in result.limitations}
    assert sorted(limitations) == [
        "multiservizi-anip/anip_ipca_consuntivo",
        "multiservizi-anip/renewal_not_signed_by_anip",
    ]
    accession = limitations["multiservizi-anip/renewal_not_signed_by_anip"]
    for decorrenza in ("July 2025", "May 2026", "October 2026"):
        assert decorrenza in accession.remediation
