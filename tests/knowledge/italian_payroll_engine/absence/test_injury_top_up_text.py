"""The pay of a work injury in eight CCNLs, from the clause of each.

- Edilizia industria, impiegati (testo coordinato 2025, PDF 22363708bbe4),
  arts. 66-67 (pp. 51-52): the whole pay for six months, over six years 75%
  for three more, then 50% to the recovery, "all'impiegato non in prova".
- Farmacie municipalizzate (2022, PDF 31dbf30a09f9), art. 32 cc. 6-9 (p. 25):
  100% for six months and 50% for the next six, INAIL's part "anticipate
  dalle aziende".
- Cineaudiovisivi (2025, PDF 2fa6b9899a19), art. 34 (pp. 26-27): "l'intera
  retribuzione per il detto periodo", to the recovery.
- Chimica PMI (2010, PDF 7bd67ca8e62e), arts. 44-45 (pp. 200 and 209), Chimica
  Concia: 65 working days in full, 85 over six years, then 2/3 and 1/2.
- Panificazione artigianato (2024, PDF 8a29e01b3f00), art. 46 (p. 60): 100% of
  the net pay to the recovery.
- Recapito (2011, PDF aaec9fe6e382), art. 46 c. 11 (p. 45): 100% to the
  recovery, "al lavoratore non in prova".
- Panificazione Assipan (2025, PDF 8533abbd8719), art. 45 (p. 57): "le parti
  fanno riferimento alle norme di legge".
- Cooperative sociali (2023-2025, PDF 3ed1d0909895), art. 72 (p. 105): "dal 1°
  giorno di assenza e fino al 180° giorno".

Injury of Wednesday 4 March 2026, recovered on the 13th: the day of the injury
is worked pay, 5, 6 and 7 March are the waiting days, 8 to 13 are six calendar
days of INAIL at 60%. The daily base includes extra months: x 14 / 12 for
most clauses, x 13 / 12 for Chimica and Panificazione artigianato, and
x 13.5 / 12 for Cooperative sociali. By 26ths or 25ths the days are 3 and 5,
by the hours of a five-day week 2 and 5.
"""

from __future__ import annotations

from datetime import date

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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_EDILIZIA = "edilizia-ance-impiegati"
_FARMACIE = "farmacie-municipalizzate-assofarm"
_CHIMICA = "chimica-affini-pmi-unionchimica"
_RECAPITO = "recapito-corrispondenza-fise"
_LEVELS = {
    _EDILIZIA: ("4", WorkerCategory.IMPIEGATO),
    _FARMACIE: ("1", WorkerCategory.IMPIEGATO),
    "cinema-audiovisivi-industria": ("4", WorkerCategory.OPERAIO),
    _CHIMICA: ("C", WorkerCategory.OPERAIO),
    "panificazione-artigianato-confartigianato": ("A2", WorkerCategory.OPERAIO),
    _RECAPITO: ("4", WorkerCategory.OPERAIO),
    "panificazione-assipan": ("IIIB", WorkerCategory.OPERAIO),
    "cooperative-sociali": ("C1", WorkerCategory.OPERAIO),
}
_HIRED = date(2025, 1, 1)
_SEVEN_YEARS = date(2019, 1, 1)
_MARCH = WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 13))


def _injury(
    ccnl_id: str,
    event: WorkInjuryEvent = _MARCH,
    hired: date = _HIRED,
    probation_until: date | None = None,
) -> tuple[str, str, str, str]:
    """Run the month the injury ends in.

    Returns:
        The waiting days, the INAIL indemnity, the top-up of the company and
        whether it advances the indemnity.
    """
    level, category = _LEVELS[ccnl_id]
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, event.ended_on.month),
            payment_date=date(2026, event.ended_on.month, 27),
            facts=PeriodFacts(events=(event,)),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, None, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    paid = {key: str(value) for key, value in decision.inputs.items()}
    return (
        paid["carenza"],
        paid["indemnity"],
        paid["integration"],
        paid["indemnity_advanced"],
    )


@pytest.mark.census("edilizia-ance-impiegati")
def test_edilizia() -> None:
    """2,095.89 a month, 12.1150 an hour: 16 hours 193.85, 40 hours 484.60.

    INAIL: 12.1150 x 40 / 6 x 60% x 6 x 14 / 12 = 339.22;
    484.60 - 339.22 = 145.38.
    """
    assert _injury(_EDILIZIA) == ("193.85", "339.22", "145.38", "no")


@pytest.mark.census("farmacie-municipalizzate-assofarm")
def test_farmacie() -> None:
    """2,109.97 / 26 = 81.153: 3 days 243.46; 5 days 405.76 - 341.50 = 64.26.

    INAIL's six calendar days: 292.71 x 14 / 12 = 341.50.
    """
    assert _injury(_FARMACIE) == ("243.46", "341.50", "64.26", "yes")


@pytest.mark.census("cinema-audiovisivi-industria")
def test_cinema() -> None:
    """1,710.32 / 26 = 65.782: 3 days 197.34; 5 days 328.91 - 276.81 = 52.10.

    INAIL's six calendar days: 237.27 x 14 / 12 = 276.81.
    """
    paid = _injury("cinema-audiovisivi-industria")
    assert paid == ("197.34", "276.81", "52.10", "no")


def test_chimica() -> None:
    """2,033.35 / 25 = 81.334: 3 days 244.00; 5 days 406.67 - 302.10 = 104.57.

    INAIL's six calendar days: 278.86 x 13 / 12 = 302.10.
    """
    assert _injury(_CHIMICA) == ("244.00", "302.10", "104.57", "no")


@pytest.mark.census("panificazione-artigianato-confartigianato")
def test_panificazione_artigianato() -> None:
    """1,883.17 / 26 = 72.430: 3 days 217.29; 5 days 362.15 less the INAIL net.

    INAIL's six days: 261.25 x 13 / 12 = 283.02 paid net. That stands for
    283.02 / 0.9056 = 312.52 gross: 362.15 - 312.52 = 49.63.
    Here 0.9056 = 1 - 0.0919 INPS - 0.0025 FSBA (20 employees).
    """
    paid = _injury("panificazione-artigianato-confartigianato")
    assert paid == ("217.29", "283.02", "49.63", "no")


def test_recapito() -> None:
    """1,577.92 / 26 = 60.689: 3 days 182.07; 5 days 303.45 - 255.39 = 48.06.

    INAIL's six calendar days: 218.90 x 14 / 12 = 255.39.
    """
    assert _injury(_RECAPITO) == ("182.07", "255.39", "48.06", "no")


@pytest.mark.census("panificazione-assipan")
def test_assipan() -> None:
    """The law alone: 60% of 3 x 2,000.35 / 26 = 138.49, no top-up.

    INAIL's six calendar days: 277.51 x 14 / 12 = 323.76.
    """
    assert _injury("panificazione-assipan") == ("138.49", "323.76", "0", "no")


@pytest.mark.parametrize(
    ("ccnl_id", "waiting"),
    [(_EDILIZIA, "116.31"), (_CHIMICA, "146.40"), (_RECAPITO, "109.24")],
)
def test_the_law_alone_in_the_probation(ccnl_id: str, waiting: str) -> None:
    """60% of the waiting days, no top-up."""
    paid = _injury(ccnl_id, hired=date(2026, 2, 1), probation_until=date(2026, 4, 30))
    assert (paid[0], paid[2]) == (waiting, "0")


@pytest.mark.parametrize(
    ("ccnl_id", "hired", "last", "integration"),
    [
        # 1 to 9 July in full, 7 days 678.44 less 9 of INAIL at 75%:
        # 545.17 x 14 / 12 = 636.04. Half pay from the 10th is below INAIL.
        (_EDILIZIA, _HIRED, date(2026, 7, 28), "42.40"),
        # Over six years, 13 days at three quarters give 957.98, below INAIL.
        # The full band, 2,124.75 a month: 687.78 less 644.79 = 42.99.
        (_EDILIZIA, _SEVEN_YEARS, date(2026, 7, 28), "42.99"),
        # 1 to 9 July: 8 days of 26ths, 649.22 less 548.84 x 14 / 12.
        (_FARMACIE, _HIRED, date(2026, 7, 28), "8.91"),
    ],
)
def test_the_full_pay_ends_after_six_months(
    ccnl_id: str, hired: date, last: date, integration: str
) -> None:
    """Injury of 9 January: six months from the 10th end on 9 July."""
    paid = _injury(ccnl_id, WorkInjuryEvent(date(2026, 1, 9), last), hired)
    assert paid[2] == integration


@pytest.mark.parametrize(
    ("hired", "last", "integration"),
    [
        # 1 to 10 April, the 82nd to the 91st day: 9 days of 25ths 732.01 less
        # 77.461 x (9 x 60% + 75%) x 13 / 12 = 516.08 of INAIL.
        (_HIRED, date(2026, 4, 28), "215.93"),
        # Over six years to 8 May, the 119th day: 2,072.08 a month, 7 days
        # 580.18 less 78.936 x 75% x 8 x 13 / 12 = 513.08.
        (_SEVEN_YEARS, date(2026, 5, 28), "67.09"),
    ],
)
def test_the_working_days_of_chimica(hired: date, last: date, integration: str) -> None:
    """65 and 85 working days are 91 and 119 calendar days after 9 January."""
    paid = _injury(_CHIMICA, WorkInjuryEvent(date(2026, 1, 9), last), hired)
    assert paid[2] == integration


@pytest.mark.census("cooperative-sociali")
def test_the_last_day_of_cooperative_sociali() -> None:
    """Injury of 4 January: 3 July is day 180, topped up by 9.39.

    A day is 59.43. For three days INAIL pays
    1,545.21 / 165 x 38 / 6 x 0.75 x 3 x 13.5 / 12 = 150.13.
    The target of 178.29 less 150.13 leaves 28.16 for three days.
    """
    paid = [
        _injury("cooperative-sociali", WorkInjuryEvent(date(2026, 1, 4), last))[2]
        for last in (date(2026, 7, 2), date(2026, 7, 3), date(2026, 7, 4))
    ]
    assert paid == ["18.77", "28.16", "28.16"]
