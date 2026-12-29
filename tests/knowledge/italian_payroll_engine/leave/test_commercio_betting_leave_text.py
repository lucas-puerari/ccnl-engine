"""Commercio, agenzie di scommesse: protocol 2, art. 5 (2026 text, PDF pp. 512-513).

"Il personale di cui al presente accordo ha diritto ad un periodo di ferie
annuali nella misura di ventisei giorni lavorativi" and "Nelle ipotesi di
risoluzione del rapporto di lavoro, l'indennità sostitutiva delle ferie si
calcola dividendo per ventisei la retribuzione mensile": the 26 days and
the divisor 26 of art. 162 of the CCNL, which an employer of the
sub-sector keeps.  "Nei confronti dei lavoratori assunti antecedentemente
al 1.1.2000 che già usufruivano di un periodo di ferie di trenta giorni
lavorativi verranno mantenute le condizioni di miglior favore": thirty days
for a worker of the cohort stated to have had them (role
``ferie_trenta_giorni``), 30 twelfths of a day credited in January 2026
against 26 for the others and for a hire of 1 January 2000.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period


@pytest.mark.census("commercio-confcommercio")
def test_a_betting_agency_pays_the_ferie_left_at_one_twenty_sixth() -> None:
    """26 working days of ferie, the indemnity at the monthly pay over 26."""
    ccnl, unknown = with_subsector(
        load_ccnl("commercio-confcommercio"), "agenzie_scommesse", None, level_code="5"
    )
    work = ccnl.work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    assert rules.termination is not None

    assert not unknown
    assert rules.default_annual_days == Decimal(26)
    assert rules.termination.ferie_divisor == Decimal(26)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hired", "roles", "twelfths"),
    [
        (date(1999, 12, 31), frozenset({"ferie_trenta_giorni"}), 30),
        (date(1999, 12, 31), frozenset(), 26),
        (date(2000, 1, 1), frozenset({"ferie_trenta_giorni"}), 26),
    ],
    ids=["hired-1999-had-thirty", "hired-1999", "hired-2000"],
)
def test_the_thirty_days_of_the_workers_hired_before_2000(
    hired: date, roles: frozenset[str], twelfths: int
) -> None:
    """Twelfths of a day of ferie a January 2026 run credits."""
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="5",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hired, None),
        roles=roles,
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=employment,
        employer=replace(EMPLOYER, subsector="agenzie_scommesse"),
    )
    (ferie,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    )

    assert Decimal(ferie.accrued_twelfths) == Decimal(twelfths)
