"""The fixed-term contracts of Commercio, against the 2026 text.

Arts. 72-80 (PDF pp. 85-89) set causali, trial, percentage limits, the
right of precedence and the monitoring: none of them moves the payslip. What
does:

- Art. 77 (PDF p. 88): the contracts for the peaks of the tourist resorts
  "siano riconducibili a ragioni di stagionalità, pertanto esclusi da
  limitazioni quantitative ai sensi dell'art. 23, co. 2, lett. c) del
  D.Lgs. n. 81/2015". The seasonality is about the limits of D.Lgs.
  81/2015, not the NASpI surcharge: L. 92/2012 art. 2 c. 29 lett. b spares
  only the seasonal activities of DPR 1525/1963 (and the Bolzano CCNLs). So
  such a contract states ``NaspiExclusion.NONE`` and pays the 1.4% of c. 28,
  0.5 points more for each renewal (D.L. 87/2018 art. 3 c. 2).
- Art. 81 (PDF p. 90): the "contratto a tempo determinato di sostegno
  all'occupazione" pays "per i primi sei mesi, di 2 livelli inferiori e per
  il restante periodo di un livello inferiore rispetto alla qualifica
  indicata nel contratto di assunzione". The employer states the lowered
  level as the ``level_code`` of the month (level 6 for a level 4 contract
  in its first six months): the pay of a level is tested with the tables.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 1, 1)


def _surcharge(contract: FixedTerm) -> object:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED, date(2026, 12, 31)),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "inps_employer"]
    return decision.inputs["naspi_surcharge_rate"]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("renewals", "rate"),
    [(0, Decimal("0.014")), (1, Decimal("0.019"))],
    ids=["first-contract", "one-renewal"],
)
def test_a_peak_contract_of_art_77_pays_the_naspi_surcharge(
    renewals: int, rate: Decimal
) -> None:
    """1.4%, 0.5 points more a renewal: the peaks are not DPR 1525 seasons."""
    contract = FixedTerm(renewals=renewals, naspi_exclusion=NaspiExclusion.NONE)

    assert _surcharge(contract) == rate
