"""Half of the salary in a criminal precautionary suspension, public sector.

Which pay the clause halves: the tabellare, or the salary with its
differentials. March 2026, whole month, nothing else due.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

_HEALTH = "dirigenza-sanitaria-area-sanita-aran"
_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"


@pytest.mark.parametrize(
    ("agreement", "level", "code", "monthly", "ria", "paid"),
    [
        pytest.param(
            "sanita-aran",
            "PROFESSIONISTI",
            "dep",
            "92.31",
            "0",
            "1038.29",
            marks=pytest.mark.census("sanita-aran"),
            id="health-area",
        ),
        pytest.param(
            "sanita-aran",
            "COLLABORATORE_RICERCA_SANITARIA",
            "dep",
            "92.31",
            "50",
            "1134.45",
            marks=pytest.mark.census("sanita-aran"),
            id="health-research",
        ),
        pytest.param(
            "funzioni-locali-aran",
            "ISTRUTTORI",
            "differenziale",
            "57.69",
            "0",
            "1038.66",
            marks=pytest.mark.census("funzioni-locali-aran"),
            id="local-differential",
        ),
        pytest.param(
            "funzioni-locali-aran",
            "ISTRUTTORI",
            "assegno_personale_riassorbibile",
            "57.69",
            "0",
            "1009.82",
            marks=pytest.mark.census("funzioni-locali-aran"),
            id="local-personal-allowance",
        ),
        pytest.param(
            "funzioni-centrali-aran",
            "FUNZIONARI",
            "differenziale_stipendiale",
            "173.08",
            "60",
            "1260.54",
            marks=pytest.mark.census("funzioni-centrali-aran"),
            id="ministries-differential",
        ),
        pytest.param(
            "funzioni-centrali-aran",
            "FUNZIONARI",
            "indennita_posizione_organizzativa",
            "269.23",
            "0",
            "1114.00",
            marks=pytest.mark.census("funzioni-centrali-aran"),
            id="ministries-position",
        ),
        pytest.param(
            _HEALTH,
            "DIRIGENTE",
            "posizione_variabile",
            "300",
            "100",
            "2023.30",
            marks=pytest.mark.census("dirigenza-sanitaria-area-sanita-aran"),
            id="health-manager",
        ),
        pytest.param(
            _MEDICAL,
            "DIRIGENTE",
            "posizione_variabile",
            "300",
            "0",
            "1923.30",
            marks=pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran"),
            id="physician",
        ),
    ],
)
def test_the_salary_is_halved_and_the_ria_is_whole(
    agreement: str, level: str, code: str, monthly: str, ria: str, paid: str
) -> None:
    """Half of the pay the clause names, plus the RIA.

    - Public health, 2016-2018 art. 68 c. 7, p. 82, "stipendio tabellare":
      2,076.58 / 2 = 1,038.29. For the research support staff the differentials
      are "incrementi stabili dello stipendio tabellare" (research CCNL
      art. 4 c. 1, p. 7): (2,076.58 + 92.31) / 2 + 50.00 = 1,134.45.
    - Local authorities, 2022-2024 art. 50(7), p. 67, "stipendio", which
      holds the differentials (2019-2021 art. 73(1)(a), p. 94) and not the
      personal allowances: (2,019.63 + 57.69) / 2 = 1,038.66, or 1,009.82.
    - Ministries, c84769 art. 64(7), p. 79, with c151362 arts. 44 and 48,
      pp. 60 and 62: (2,227.99 + 173.08) / 2 + 60.00 = 1,260.54; a position
      pay is not salary, 2,227.99 / 2 = 1,114.00.
    - Health managers, 2019-2021 art. 51 c. 7, p. 86: 3,846.60 / 2 = 1,923.30
      plus the RIA; position, specificity and exclusivity pay are not due.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
            ria_monthly=Decimal(ria),
        ),
        ccnl_id=agreement,
        level_code=level,
        individual_elements=(IndividualElement(code, Decimal(monthly)),)
        + ((IndividualElement("ria", Decimal(ria)),) if ria != "0" else ()),
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal(paid)
