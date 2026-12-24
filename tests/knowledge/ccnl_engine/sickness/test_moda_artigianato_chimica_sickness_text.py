"""Area Tessile-Moda Chimica-Ceramica artigianato, art. 98, the sickness pay.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 116-118), of the net pay:

- Chimica, Gomma Plastica, Vetro: over 6 days "100% a partire dal 1° giorno e
  fino al 180° giorno"; up to 6 days 100% "a partire dal 4° giorno";
- Ceramica: over 6 days 100% "nel periodo compreso tra il 4° e il 150° giorno"
  and "65% della retribuzione per i primi tre giorni"; from 4 to 6 days 100%
  "dal 4° al 6° giorno"; the impiegati by "le disposizioni di legge in vigore".

The law is art. 6 of the R.D.L. 1825/1924: the whole pay for a month and half for
two more, two and four over ten years of service.

A day is a 26th, Monday to Saturday: chimica level 3 1,649.46 / 26 = 63.4408,
ceramica level D 1,621.73 / 26 = 62.3742.  INPS pays an operaio 50% from the 4th
day, two thirds from the 21st, grossed up by 1 / 0.9081 against the net pay.
"""

from __future__ import annotations

from datetime import date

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
from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_KEYS = ("carenza_pay", "inps_indemnity", "employer_integration")
_IMPIEGATO, _OPERAIO = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_SHORT = (date(2026, 3, 2), date(2026, 3, 6))
_LONG = (date(2026, 3, 2), date(2026, 3, 13))


def _sick(
    subsector: str,
    category: WorkerCategory,
    days: tuple[date, date],
    hired: date = date(2025, 1, 1),
) -> tuple[str, ...]:
    """Pay the month of the last of ``days``, those of the illness.

    Returns:
        The waiting days, the INPS part and the top-up.
    """
    until = days[1]
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(until.year, until.month),
            payment_date=until,
            employment=Employment(
                ccnl_id="tessile-moda-artigianato-confartigianato",
                level_code="D" if subsector == "ceramica" else "3",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            facts=PeriodFacts(events=(SicknessEpisode("s", *days),)),
        )
    )
    decision = next(d for d in result.decisions if d.capability == "sickness")
    return tuple(str(decision.inputs[key]) for key in _KEYS)


@pytest.mark.parametrize("subsector", ["chimica", "vetro"])
def test_chimica_pays_the_first_days_of_a_long_illness_alone(subsector: str) -> None:
    """Five days: two at 126.88 less 63.44 / 0.9081 = 57.02.

    Twelve: the first three whole, 190.32; eight 507.53 less 253.77 / 0.9081 =
    228.08.
    """
    assert _sick(subsector, _OPERAIO, _SHORT) == ("0.00", "63.44", "57.02")
    assert _sick(subsector, _OPERAIO, _LONG) == ("190.32", "253.77", "228.08")


def test_an_illness_of_six_days_is_short() -> None:
    """2-7 March no waiting day; a seventh day, the Sunday, brings the three."""
    six = (date(2026, 3, 2), date(2026, 3, 7))
    seven = (date(2026, 3, 2), date(2026, 3, 8))
    assert _sick("chimica", _OPERAIO, six)[0] == "0.00"
    assert _sick("chimica", _OPERAIO, seven)[0] == "190.32"


def test_ceramica_pays_65_per_cent_of_the_first_days() -> None:
    """Three days 187.12, 65% 121.63; eight 499.00 less 249.50 / 0.9081."""
    assert _sick("ceramica", _OPERAIO, _SHORT) == ("0.00", "62.38", "56.06")
    assert _sick("ceramica", _OPERAIO, _LONG) == ("121.63", "249.50", "224.25")


def test_ceramica_stops_at_the_150th_day() -> None:
    """From 5 January the 150th day is 3 June, chimica going on to 3 July.

    June, three days to the 3rd: 187.12 less two thirds 124.75 / 0.9081 = 49.77.
    """
    june = (date(2026, 1, 5), date(2026, 6, 30))
    july = (date(2026, 1, 5), date(2026, 7, 31))
    assert _sick("ceramica", _OPERAIO, june)[2] == "49.77"
    assert _sick("ceramica", _OPERAIO, july)[2] == "0.00"
    assert _sick("chimica", _OPERAIO, july)[2] == "50.61"


@pytest.mark.parametrize(
    ("hired", "top_ups"),
    [
        (date(2025, 1, 1), ["810.87", "124.75", "0.00"]),
        (date(2010, 1, 1), ["1533.90", "830.87", "95.87"]),
    ],
    ids=["one-year", "sixteen-years"],
)
def test_the_impiegati_of_ceramica_have_the_pay_of_the_law(
    hired: date, top_ups: list[str]
) -> None:
    """From 5 January the 30th day is 3 February, the 90th 4 April.

    One year: February two days whole, 124.75, and 22 at half, 686.12; April four
    at half.  Sixteen years, five steps, 1,661.73: two months whole to 5 March,
    then half, the whole of April and
    three days to 3 July, 95.87.  No waiting day is unpaid.
    """
    assert _sick("ceramica", _IMPIEGATO, _SHORT, hired)[0] != "0.00"
    start = date(2026, 1, 5)
    paid = [
        _sick("ceramica", _IMPIEGATO, (start, last), hired)
        for last in (date(2026, 2, 28), date(2026, 4, 30), date(2026, 7, 31))
    ]
    assert [p[2] for p in paid] == top_ups
    assert {p[1] for p in paid} == {"0.00"}


def test_the_impiegati_of_chimica_have_the_pay_of_everybody() -> None:
    """No INPS indemnity: the firm pays the eight days whole, 507.53."""
    assert _sick("chimica", _IMPIEGATO, _LONG) == ("190.32", "0.00", "507.53")
