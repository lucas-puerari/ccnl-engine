"""The twelve months of the quattordicesima, in the clauses of ten CCNLs.

Eight clauses name them: "al periodo dal 1° luglio dell'anno precedente al 30
giugno dell'anno in corso" (Autoscuole art. 19, Logistica art. 19), "dal 1°
luglio al 30 giugno" (Edilizia ANCE art. 64), the twelve months before 1 July
(Commercio art. 221, FIPE art. 184, Turismo art. 161).  Terme art. 37 and Studi
art. 143 name the payment alone, with the June pay and by 30 June: there July to
June is our reading.  The day of the payment, in July for seven of them, does
not move the twelve months nor the pay, that of June.

A worker hired on 17 March 2026, full time, June 2026, the monthly pay of the
level on the tables in force.  March has 15 days of service:

- "superiori ai 15 giorni", so April to June, 3/12.  Autoscuole level 3:
  (987.04 + 439.83 + 10.33) x 3/12 = 246.76 + 109.96 + 2.58 = 359.30.
  Logistica level 3: (1,916.84 + 30.00 of EPA) x 3/12 = 479.21 + 7.50 = 486.71;
  viaggiante H1: (1,856.87 + 28.33) x 3/12 = 471.30.  Edilizia level 4:
  391.08 + 130.31 + 2.58 = 523.97.  Terme level 3: 298.37 + 129.11 = 427.48.
- "superiori o uguali a 15 giorni", so March too, 4/12.  Commercio level 5:
  (1,136.07 + 521.94) x 4/12 = 552.67.  Studi level 3S: 1,722.01 / 3 = 574.00.
- FIPE adds the fractions up, a twelfth for every 30 calendar days and one for a
  rest of 15 or more: 106 days are three and 16 left, 4/12.  Level 3:
  1,800.73 / 3 = 600.24; ristorazione collettiva 1,757.14 / 3 = 585.71.
- Turismo counts the days in twenty-sixths: 13 working days from Monday to
  Saturday are half a twelfth.  Level 4: 1,695.69 x 3.5 / 12 = 494.58.

Two of them start from the pay printed in the tables: Commercio, accordo
integrativo of 28 March 2024, pp. 64-65 of the text of Uiltucs (sha256
980356a766c5), "V 1136,07 521,94 1658,01"; Logistica, testo unico of 25
September 2025, p. 80 (sha256 99d743d09249), "3° (+38,79) 1.916,84 30,00".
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_HIRED = date(2026, 3, 17)
_LEVELS = {
    "autoscuole-unasca": "3",
    "aziende-termali-federterme": "3",
    "commercio-confcommercio": "5",
    "edilizia-ance-impiegati": "4",
    "logistica-trasporto-confetra": "3",
    "logistica-trasporto-confetra-viaggiante": "H1",
    "pubblici-esercizi-fipe-angem": "3",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva": "3",
    "studi-professionali-confprofessioni": "3S",
    "turismo-federalberghi": "4",
}


@pytest.mark.parametrize(
    ("ccnl", "amount"),
    [
        ("autoscuole-unasca", "359.30"),
        ("aziende-termali-federterme", "427.48"),
        ("commercio-confcommercio", "552.67"),
        ("edilizia-ance-impiegati", "523.97"),
        ("logistica-trasporto-confetra", "486.71"),
        ("logistica-trasporto-confetra-viaggiante", "471.30"),
        ("pubblici-esercizi-fipe-angem", "600.24"),
        ("pubblici-esercizi-fipe-angem-ristorazione-collettiva", "585.71"),
        ("studi-professionali-confprofessioni", "574.00"),
        ("turismo-federalberghi", "494.58"),
    ],
)
def test_the_run_of_june_counts_to_the_thirtieth(ccnl: str, amount: str) -> None:
    """Hired on 17 March: the months to June, whenever it is paid."""
    worker = {"level_code": _LEVELS[ccnl], "roles": frozenset()}
    result = run("fourteenth", 6, ccnl=ccnl, hired=_HIRED, employment=worker)

    assert result.period_gross == Decimal(amount)


@pytest.mark.parametrize("ccnl", _LEVELS)
def test_a_run_of_july_is_refused(ccnl: str) -> None:
    """It would count July too, on the pay of July: the error names June."""
    worker = {"level_code": _LEVELS[ccnl], "roles": frozenset()}

    with pytest.raises(InvalidInputError, match=r"PayrollRun\.fourteenth\(2026, 6\)"):
        run("fourteenth", 7, ccnl=ccnl, hired=_HIRED, employment=worker)


@pytest.mark.parametrize(
    ("level", "amount"), [("IV", "1468.88"), ("I", "1992.60")], ids=["fourth", "first"]
)
def test_a_clause_without_a_day_pays_the_pay_of_july(level: str, amount: str) -> None:
    """Vigilanza Federdat art. 129, p. 65: "entro il 15 Luglio", no day of the pay.

    The table rises on 1 July 2026, from 1,338.85 and 1,788.31: the employer who
    pays in July pays the new amount, declared as our reading.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.fourteenth(2026, 6),
            payment_date=date(2026, 7, 15),
            employment=Employment(
                ccnl_id="vigilanza-privata-federdat-gpg",
                level_code=level,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2024, 1, 1)),
                seniority=SeniorityFact.since(
                    date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=PeriodState.zero(),
        )
    )

    assert result.period_gross == Decimal(amount)
