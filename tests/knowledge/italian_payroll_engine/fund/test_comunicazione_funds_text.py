"""Area comunicazione: EBNA, SAN.ARTI. and Fon.Te., and the pay owed in their place.

- Accordo interconfederale of 17 December 2021 (scanned PDF, pp. 2-4), in force
  from 1 June 2022 with the renewal of 16 May 2022 (PDF p. 2): "euro 11,65 mensili
  per dodici mensilità (dovuta per intero anche per i lavoratori con contratto
  part-time e con contratto di apprendistato)"; who does not pay it owes the worker
  "€ 30 lordi mensili per 13 mensilità".
- Art. 17 n. 4 of 2018 (PDF p. 13): the element "incide su tutti gli istituti
  retributivi di legge e contrattuali, compresi quelli indiretti o differiti,
  escluso il TFR"; in proportion for the part-timer and at the percentage of the
  apprentice.
- Art. 18 (PDF pp. 15-16): SAN.ARTI., "10,42 euro mensili per 12 mensilità", the
  fixed terms of twelve months at least included; without it an "elemento aggiuntivo
  della retribuzione (E.A.R.) pari a 25€ lordi mensili per 13 mensilità così come
  previsto dal presente CCNL": read as the element of art. 17.
- Art. 55 (PDF p. 49): the supplementary pension, 1% of the worker and 1% of the
  firm on the "retribuzione tabellare".

Level 4, March 2026: 1,808.56; December 1,848.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import OvertimeEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    PensionFundEnrolment,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import (
    BOTH_FUNDS,
    NO_FUND,
    artisan,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_HALF: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
_APPRENTICE: dict[str, Any] = {
    "contract_type": Apprentice(months_elapsed=2, track="artigiane_gruppo_2")
}
_TERM: dict[str, Any] = {"contract_type": FixedTerm(renewals=0)}


def _posted(result: PeriodResult, fund: str) -> list[Decimal]:
    return amounts(result, f"{fund}_2026")


@pytest.mark.parametrize("worker", [{}, _HALF, _APPRENTICE], ids=["full", "pt", "app"])
def test_what_the_firm_pays_the_funds(worker: dict[str, Any]) -> None:
    """The whole amounts, with the 10% of INPS on what is not a social cushion.

    EBNA: 43.84 euro a year of services, 0.37 a month; SAN.ARTI. 1.04.
    """
    result = artisan(**worker)

    assert _posted(result, "ebna") == [Decimal("11.65"), Decimal("0.37")]
    assert _posted(result, "sanarti") == [Decimal("10.42"), Decimal("1.04")]
    assert (
        amounts(result, "allowance_ebna_element")
        == amounts(result, "allowance_sanarti_element")
        == []
    )


@pytest.mark.parametrize(
    ("worker", "ebna", "sanarti", "gross"),
    [
        ({}, "30.00", "25.00", "1863.56"),
        (_HALF, "15.00", "12.50", "931.78"),
        (_APPRENTICE, "18.00", "15.00", "1118.14"),
    ],
    ids=["full-time", "half-time", "apprentice-at-60"],
)
def test_what_a_firm_that_pays_no_fund_owes_the_worker(
    worker: dict[str, Any], ebna: str, sanarti: str, gross: str
) -> None:
    """The two elements are pay of the month."""
    result = artisan(funds=NO_FUND, **worker)

    assert amounts(result, "allowance_ebna_element") == [Decimal(ebna)]
    assert amounts(result, "allowance_sanarti_element") == [Decimal(sanarti)]
    assert _posted(result, "ebna") == _posted(result, "sanarti") == []
    assert result.period_gross == Decimal(gross)


def _of(result: PeriodResult, text: str) -> str:
    return str(sum(amounts(result, text), Decimal(0)))


@pytest.mark.parametrize(
    ("paid", "hour", "ill", "ratei"),
    [
        (BOTH_FUNDS, "141.13", "208.68", "461.63"),
        (BOTH_FUNDS - {"ebna"}, "143.47", "212.14", "469.13"),
        (BOTH_FUNDS - {"sanarti"}, "143.08", "211.56", "467.88"),
        (NO_FUND, "145.42", "215.02", "475.38"),
    ],
    ids=["both", "no-ebna", "no-sanarti", "none"],
)
def test_the_elements_are_in_every_institute(
    paid: frozenset[str], hour: str, ill: str, ratei: str
) -> None:
    """With 30.00, 25.00 or 55.00 more a month.

    Ten hours of overtime, 1,863.56 / 173 x 13.5 = 145.42; the first three days of an
    illness, 1,863.56 / 26 x 3 = 215.02; three twelfths of the tredicesima of a worker
    of 2020, (1,846.51 + 55.00) / 4 = 475.38.
    """
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(10))
    illness = SicknessEpisode("E1", date(2026, 3, 9), date(2026, 3, 20))
    years: dict[str, Any] = {"hired": date(2020, 1, 1), "ended": date(2026, 3, 31)}

    assert _of(artisan(overtime, funds=paid), "2026-03-regular_evt0") == hour
    assert _of(artisan(illness, funds=paid), "2026-03-regular_evt0_crnz") == ill
    assert _of(artisan(funds=paid, **years), "extra_month_thirteenth") == ratei


def test_the_elements_stay_out_of_the_tfr() -> None:
    """1,808.56 / 13.5 = 133.97, less the INPS 0.50% of the whole pay: 9.04, 9.32."""
    assert _of(artisan(), "tfr_") == "124.92"
    assert _of(artisan(funds=NO_FUND), "tfr_") == "124.65"


def test_the_superminimo_is_in_the_hour() -> None:
    """Arts. 60 and 65, "la retribuzione mensile per 173": 1,908.56 / 173 x 13.5."""
    own = (IndividualElement("superminimo", Decimal(100)),)
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(10))

    assert (
        _of(artisan(overtime, individual_elements=own), "2026-03-regular_evt0")
        == "148.93"
    )


@pytest.mark.parametrize(
    ("last", "fund", "element"),
    [
        (date(2026, 12, 31), ["10.42", "1.04"], ["25"]),
        (date(2026, 12, 30), [], []),
    ],
    ids=["twelve-months", "a-day-less"],
)
def test_the_fixed_term_and_the_health_fund(
    last: date, fund: list[str], element: list[str]
) -> None:
    """A term of twelve months at least; the EBNA share is of every worker."""
    result = artisan(ended=last, **_TERM)
    without = artisan(ended=last, funds=NO_FUND, **_TERM)

    assert _posted(result, "sanarti") == [Decimal(a) for a in fund]
    assert _posted(result, "ebna") == [Decimal("11.65"), Decimal("0.37")]
    assert amounts(without, "allowance_sanarti_element") == [
        Decimal(a) for a in element
    ]
    assert amounts(without, "allowance_ebna_element") == [Decimal(30)]


def test_the_supplementary_pension() -> None:
    """1% and 1% of 1,808.56, not of the increments of who was hired in 2020."""
    enrolled = PensionFundEnrolment(
        fund_code="FONTE", employee_rate=Decimal("0.01"), tfr_to_fund=True
    )
    result = artisan(hired=date(2020, 1, 1), pension_fund=enrolled)

    assert result.period_gross == Decimal("1846.51")
    assert amounts(result, "pension_fund_employee") == [Decimal("18.09")]
    assert amounts(result, "pension_fund_employer") == [Decimal("18.09")]
    assert amounts(result, "pension_solidarity") == [Decimal("1.81")]
