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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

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
    "grafica-editoria-aieg": ("C1", WorkerCategory.IMPIEGATO),
    "marittimi-industria-armatoriale": ("IV", WorkerCategory.IMPIEGATO),
    "radiotelevisive-radiofonico": ("3", WorkerCategory.IMPIEGATO),
    "radiotelevisive-televisivo": ("4", WorkerCategory.IMPIEGATO),
    "ortofrutticoli-agrumari": ("4", WorkerCategory.IMPIEGATO),
    "cooperative-sociali": ("C1", WorkerCategory.OPERAIO),
}
_PERMANENT = Permanent()
_HIRED = date(2025, 1, 1)
_SEVEN_YEARS = date(2019, 1, 1)
_MARCH = WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 13))


def _decision(
    ccnl_id: str,
    event: WorkInjuryEvent,
    hired: date,
    probation_until: date | None,
    *,
    authorised: bool,
    contract: Apprentice | FixedTerm | Permanent = _PERMANENT,
    ends_on: date | None = None,
) -> CalculationDecision:
    """Run the month the injury ends in.

    Returns:
        The injury decision for the month.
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
                contract_type=contract,
                employment_period=EmploymentPeriod(
                    hired, ends_on, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                options={"inail_advance": "authorised"} if authorised else {},
            ),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return decision


def _injury(
    ccnl_id: str,
    event: WorkInjuryEvent = _MARCH,
    hired: date = _HIRED,
    probation_until: date | None = None,
    *,
    authorised: bool = False,
) -> tuple[str, str, str, str]:
    """Read the injury payment breakdown.

    Returns:
        Waiting pay, indemnity, top-up and whether the employer advances.
    """
    decision = _decision(ccnl_id, event, hired, probation_until, authorised=authorised)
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
    """Level 1 earns 12/24 of 25.31 in January 2026: 12.66.

    Three waiting days: 243.46 base + 1.46 step = 244.92. Five insured
    workdays: 405.76 + 2.43 = 408.19. INAIL pays six calendar days:
    2122.63 / 173 x 40 / 6 x 0.60 x 6 x 14/12 = 343.55; top-up 64.64.
    """
    assert _injury(_FARMACIE) == ("244.92", "343.55", "64.64", "yes")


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
    assert _injury("panificazione-assipan", authorised=True) == (
        "138.49",
        "323.76",
        "0",
        "yes",
    )


@pytest.mark.parametrize(
    "ccnl_id",
    [
        "grafica-editoria-aieg",
        "marittimi-industria-armatoriale",
        "panificazione-assipan",
        "radiotelevisive-radiofonico",
        "radiotelevisive-televisivo",
        "ortofrutticoli-agrumari",
    ],
)
def test_accident_day_has_no_deduction(ccnl_id: str) -> None:
    """The accident day is fully paid as ordinary pay, not as a top-up."""
    day = date(2026, 3, 9)
    decision = _decision(
        ccnl_id, WorkInjuryEvent(day, day), _HIRED, None, authorised=False
    )
    assert decision.inputs["deduction"] == 0


@pytest.mark.census("grafica-editoria-aieg")
def test_graphics_clerk_injury() -> None:
    """C1 EUR 1954.44/26, waiting x3; subtract grossed-up full INAIL.

    EUR 1954.44/170 x 40/6 x 13/12 x 60% = EUR 49.82.
    EUR 75.17 - 49.82/0.9051 = EUR 20.13. On day 91 it is
    EUR 75.17 - 62.27/0.9051 = EUR 6.37, also the last day of this case.
    """
    first = date(2026, 3, 9)
    assert _injury(
        "grafica-editoria-aieg", WorkInjuryEvent(first, date(2026, 3, 12))
    ) == ("225.51", "0.00", "0", "no")
    assert _injury(
        "grafica-editoria-aieg", WorkInjuryEvent(first, date(2026, 3, 13))
    ) == ("225.51", "49.82", "20.13", "no")
    last = WorkInjuryEvent(date(2025, 12, 31), date(2026, 4, 1))
    assert _injury("grafica-editoria-aieg", last) == ("0.00", "62.27", "6.37", "no")


@pytest.mark.census("marittimi-industria-armatoriale")
def test_shore_staff_injury() -> None:
    """IV EUR 1940.49/26, waiting x3; subtract the entire INAIL indemnity.

    EUR 1940.49/173 x 40/6 x 14/12 x 60% = EUR 52.34.
    EUR 74.63 - 52.34 = EUR 22.29; at 75% it is 74.63 - 65.43 = EUR 9.20.
    In July pay is EUR 1989.32/26 = EUR 76.51. The last protected day
    tops up EUR 76.51 - 67.08 = EUR 9.43, with no top-up on the next day.
    Three seniority increments add EUR 88.05 to the longer-band wage; two
    covered quotients of EUR 2077.37/26 less EUR 140.09 give EUR 19.70.
    """
    first = date(2026, 3, 9)
    assert _injury(
        "marittimi-industria-armatoriale", WorkInjuryEvent(first, date(2026, 3, 13))
    ) == ("223.90", "52.34", "22.29", "no")
    day_91 = WorkInjuryEvent(date(2025, 12, 31), date(2026, 4, 1))
    assert _injury("marittimi-industria-armatoriale", day_91) == (
        "0.00",
        "65.43",
        "9.20",
        "no",
    )
    last = WorkInjuryEvent(date(2025, 9, 1), date(2026, 7, 1))
    assert _injury("marittimi-industria-armatoriale", last) == (
        "0.00",
        "67.08",
        "9.43",
        "no",
    )
    after = WorkInjuryEvent(last.injury_on, date(2026, 7, 2))
    assert _injury("marittimi-industria-armatoriale", after) == (
        "0.00",
        "134.15",
        "9.43",
        "no",
    )
    assert _injury("marittimi-industria-armatoriale", after, hired=_SEVEN_YEARS) == (
        "0.00",
        "140.09",
        "19.70",
        "no",
    )


@pytest.mark.census("radiotelevisive-radiofonico", "radiotelevisive-televisivo")
@pytest.mark.parametrize(
    ("ccnl_id", "march", "last"),
    [
        (
            "radiotelevisive-radiofonico",
            ("177.91", "38.62", "16.49", "no"),
            ("0.00", "48.27", "5.82", "no"),
        ),
        (
            "radiotelevisive-televisivo",
            ("212.48", "46.13", "19.71", "no"),
            ("0.00", "57.66", "6.93", "no"),
        ),
    ],
    ids=("radio", "television"),
)
def test_broadcast_injury(
    ccnl_id: str,
    march: tuple[str, str, str, str],
    last: tuple[str, str, str, str],
) -> None:
    """Ordinary pay EUR 1541.81 or 1841.47 over 26, with three waiting days.

    Insurer: monthly / 173 x 40/6 x 13/12 x 60% or 75%. On the last day
    (91 days after injury), quotas of 59.31 and 70.82 less the grossed-up
    48.27 and 57.66 give 5.82 and 6.93 respectively.
    """
    assert (
        _injury(ccnl_id, WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13))) == march
    )
    assert (
        _injury(ccnl_id, WorkInjuryEvent(date(2025, 12, 31), date(2026, 4, 1))) == last
    )


@pytest.mark.census("ortofrutticoli-agrumari")
def test_produce_injury_ordinary() -> None:
    """EUR 1728.13/26 x 3 waiting; 66.47 - 46.62 = 19.85 afterwards.

    INAIL: EUR 1728.13/173 x 40/6 x 14/12 x 60%. On injury day 90,
    66.47 x 75% - 46.62 = EUR 3.23; on day 91 no further top-up.
    """
    ccnl_id = "ortofrutticoli-agrumari"
    assert _injury(ccnl_id, WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13))) == (
        "199.40",
        "46.62",
        "19.85",
        "no",
    )
    assert _injury(ccnl_id, WorkInjuryEvent(date(2026, 1, 2), date(2026, 4, 1))) == (
        "0.00",
        "46.62",
        "3.23",
        "no",
    )
    assert _injury(ccnl_id, WorkInjuryEvent(date(2026, 1, 2), date(2026, 4, 2))) == (
        "0.00",
        "93.23",
        "3.23",
        "no",
    )


@pytest.mark.census("ortofrutticoli-agrumari")
@pytest.mark.parametrize(
    ("probation_until", "top_up"),
    [(None, "3.03"), (date(2026, 3, 31), "0")],
    ids=("after-probation", "in-probation"),
)
def test_produce_apprentice_injury(probation_until: date | None, top_up: str) -> None:
    """EUR 1618.40/26 x 3 waiting, then 75% of EUR 62.245 less EUR 43.66."""
    injury = _decision(
        "ortofrutticoli-agrumari",
        WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),
        date(2026, 3, 1),
        probation_until,
        authorised=False,
        contract=Apprentice(0, track="professionalizzante_meta", programme_months=36),
    )
    assert str(injury.inputs["carenza"]) == "186.74"
    assert str(injury.inputs["integration"]) == top_up


@pytest.mark.census("ortofrutticoli-agrumari")
def test_produce_fixed_term_injury_stops_at_end_of_employment() -> None:
    """Only one indemnified day (EUR 46.62) falls in the remaining term."""
    injury = _decision(
        "ortofrutticoli-agrumari",
        WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 17)),
        date(2026, 3, 1),
        None,
        authorised=False,
        contract=FixedTerm(),
        ends_on=date(2026, 3, 13),
    )
    assert str(injury.inputs["indemnity"]) == "46.62"
    assert str(injury.inputs["integration"]) == "19.85"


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
        # 1 to 9 July: 8 days of 26ths, 649.22 base + 3.90 step;
        # less 9 INAIL days: 552.129 x 14 / 12 = 644.15.
        (_FARMACIE, _HIRED, date(2026, 7, 28), "8.97"),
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
