"""Commercio, Fondo EST: the health quota of art. 106.

2026 text, PDF pp. 101-102.  Enrolled are the workers "assunti a tempo
indeterminato", full or part time, "ad esclusione dei quadri" (who have the
Qu.A.S. of art. 107).  The employer pays 10 EUR a month from September 2005,
"incrementato di euro 3,00 mensile, a carico del datore di lavoro" from 1
April 2025: 13.00; the worker 1 EUR from June 2011 and 1 more from January
2012: 2.00 (Fondo EST circular 1/25: "€ 13 a carico dell'azienda e € 2 euro
a carico del lavoratore (part time e full time)").  The employer that omits
it pays "un elemento distinto della retribuzione non assorbibile di importo
pari ad euro 16,00 lordi, da corrispondere per 14 mensilità e che rientra
nella retribuzione di fatto".  Protocollo aggiuntivo 1 (PDF p. 491) applies
to the operatori di vendita "Tutti gli articoli compresi nel presente CCNL
escluso quanto espressamente previsto", and has no health fund of its own:
they are enrolled as well.  The solidarity contribution of 10% on the
employer quota is due to INPS (art. 9-bis L. 166/1991).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.employment.inputs import Contract
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2024, 1, 1)


def _run(
    *,
    funds: frozenset[str] = frozenset({"ebt", "fondo_est"}),
    level_code: str = "4",
    contract_type: Contract | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    period = PayrollRun.regular(2026, 3) if run is None else run
    paid = date(2026, 3, 27) if run is None else date(2026, 12, 15)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=period,
            payment_date=paid,
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code=level_code,
                contract_type=contract_type or Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
            facts=PeriodFacts(work_province="IT-MI"),
        )
    )


def _fondo_est(result: PeriodResult) -> dict[str, Decimal]:
    return {
        e.entry_id.split("_2026-")[0] + e.entry_id.rsplit("regular", 1)[-1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.removeprefix("allowance_").startswith("fondo_est")
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize("level_code", ["4", "OV1", "OV2"])
def test_the_quota_of_a_permanent_worker(level_code: str) -> None:
    """13 EUR of the employer, 10% solidarity on it, 2 EUR of the worker."""
    assert _fondo_est(_run(level_code=level_code)) == {
        "fondo_est_er": Decimal("13.00"),
        "fondo_est_emp": Decimal("2.00"),
        "fondo_est_solidarity": Decimal("1.30"),
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level_code", "contract_type"),
    [("Q", None), ("4", FixedTerm())],
    ids=["quadro", "fixed_term"],
)
def test_a_quadro_or_fixed_term_worker_is_not_enrolled(
    level_code: str, contract_type: Contract | None
) -> None:
    """Quadri have Qu.A.S.; only permanent contracts enrol."""
    assert _fondo_est(_run(level_code=level_code, contract_type=contract_type)) == {}


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    "run",
    [PayrollRun.regular(2026, 3), PayrollRun.thirteenth(2026, 12)],
    ids=["march", "thirteenth"],
)
def test_the_omitted_quota_pays_16_euro_on_14_months(run: PayrollRun) -> None:
    """The element of 16.00 in every run of the 14, the thirteenth included."""
    result = _run(funds=frozenset({"ebt"}), run=run)

    assert list(_fondo_est(result).values()) == [Decimal("16.00")]
