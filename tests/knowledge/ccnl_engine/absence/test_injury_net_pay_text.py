"""A work injury paid up to the whole net pay: three industry CCNLs.

- Gomma (testo 2020, PDF 2ec73cf8b463), art. 38 c. 4 (p. 64): "a lui compete
  il trattamento dallo stesso articolo stabilito", art. 39 c. 9 (p. 65): "sino
  a raggiungere complessivamente l'importo netto dell'intera retribuzione
  [...] nei primi 3, 4 o 5 mesi"; chiarimento 1 (p. 67): "L'azienda
  anticiperà ai lavoratori, anche se in prova, le indennità a carico
  dell'Inail".
- Lavanderie (2023, PDF cdfa2207cd70), art. 85 (p. 116), and Calzaturiero
  (2024, PDF fd48de9dd4aa), art. 55 (p. 100): "a partire dal primo giorno di
  assenza e fino a guarigione clinica [...] fino a raggiungere il 100% della
  retribuzione netta di fatto". Neither has the company advance the INAIL
  indemnity.

Injury of Wednesday 4 March 2026, recovered on the 13th. The day of the
injury is worked pay. 5, 6 and 7 March are the three waiting days, the other
five of the 26ths, to the 13th, are INAIL's: six calendar days at 60%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_GOMMA = "gomma-plastica-federazione-gomma-plastica"
_LAVANDERIE = "lavanderie-industriali-assosistema"
_CALZATURIERO = "calzaturiero-assocalzaturifici"
_MARCH = WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 13))


def _injury(
    ccnl_id: str,
    level: str,
    event: WorkInjuryEvent,
    hired: date = date(2024, 1, 1),
    probation_until: date | None = None,
) -> dict[str, str]:
    """Run the month the injury ends in.

    Returns:
        The inputs of its decision.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, event.ended_on.month),
            payment_date=date(2026, event.ended_on.month, 27),
            facts=PeriodFacts(events=(event,)),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, None, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return {key: str(value) for key, value in decision.inputs.items()}


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_gomma() -> None:
    """2,035.06 a month: 3 days 234.82; 5 days 391.36, less 282.32 of INAIL.

    INAIL: 2,035.06 / 173 x 40 / 6 = 78.42 a day, x 60% x 6 = 282.32, which
    stands for 282.32 / 0.9051 = 311.92 gross: 391.36 - 311.92 = 79.44.
    """
    paid = _injury(_GOMMA, "F", _MARCH)
    assert (paid["deduction"], paid["carenza"]) == ("626.17", "234.82")
    assert (paid["indemnity"], paid["integration"]) == ("282.32", "79.44")
    assert paid["indemnity_advanced"] == "yes"


@pytest.mark.census("lavanderie-industriali-assosistema")
def test_lavanderie() -> None:
    """1,914.51 a month: 3 days 220.91; 5 days 368.17 less 265.60 / 0.9051."""
    paid = _injury(_LAVANDERIE, "B1", _MARCH)
    assert (paid["deduction"], paid["carenza"]) == ("589.08", "220.91")
    assert (paid["indemnity"], paid["integration"]) == ("265.60", "74.72")
    assert paid["indemnity_advanced"] == "no"


@pytest.mark.census("calzaturiero-assocalzaturifici")
def test_calzaturiero() -> None:
    """1,851.93 a month: 3 days 213.68; 5 days 356.14 less 256.42 / 0.9051.

    INAIL: 1,851.93 / 169 x 39 / 6 = 71.23 a day, x 60% x 6 = 256.42: 169 is
    the divisor of the 39-hour week of art. 29 (p. 83).
    """
    paid = _injury(_CALZATURIERO, "3", _MARCH)
    assert (paid["deduction"], paid["carenza"]) == ("569.83", "213.68")
    assert (paid["indemnity"], paid["integration"]) == ("256.42", "72.84")
    assert paid["indemnity_advanced"] == "no"


def test_the_waiting_days_of_a_short_injury() -> None:
    """2 to 6 February, a Monday: 3 to 5 in full, the 6th topped up."""
    paid = _injury(_GOMMA, "F", WorkInjuryEvent(date(2026, 2, 2), date(2026, 2, 6)))
    assert (paid["carenza"], paid["indemnity"]) == ("234.82", "47.05")
    assert paid["integration"] == "26.30"


@pytest.mark.parametrize(
    ("hired", "topped_up"),
    [(date(2024, 1, 1), False), (date(2022, 1, 1), True)],
)
def test_the_months_of_gomma_grow_with_the_seniority(
    hired: date, topped_up: bool
) -> None:
    """An injury of 25 February: the fourth month, from 26 May, over three years."""
    june = WorkInjuryEvent(date(2026, 2, 25), date(2026, 6, 19))
    assert (Decimal(_injury(_GOMMA, "F", june, hired)["integration"]) > 0) is topped_up


def test_no_top_up_in_the_probation_of_gomma() -> None:
    """Art. 39 c. 9: "non in prova": the 60% of the law, 2,021.12 a month."""
    paid = _injury(_GOMMA, "F", _MARCH, date(2026, 2, 16), date(2026, 4, 15))
    assert (paid["carenza"], paid["integration"]) == ("139.93", "0")
