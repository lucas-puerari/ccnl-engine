"""Eight agreements of shops, offices and pharmacies: the 13th and the unpaid periods.

Each says on its own page: "saranno detratti i ratei relativi ai periodi in cui
non sia stata corrisposta dal datore di lavoro la retribuzione per una delle
cause previste dal presente contratto".

- Terziario Confesercenti, text of 27 February 2026, art. 224 (PDF p. 153).
- Distribuzione moderna, text of 29 September 2025, art. 204 c. 4 (p. 59).
- CED Assoced, art. 175, renewal of 2025 (p. 30) and text of 2022 (p. 110).
- Agenti immobiliari FIAIP, text of 19 May 2025, art. 168 (p. 100).
- Ortofrutticoli e agrumari, text of 2024, art. 77 (p. 61).
- Distribuzione cooperativa, text of 2011, art. 190 c. 3 (p. 202).
- Farmacie private, text of 2021, art. 62 (p. 25), the same agreement for the
  farmacie rurali sussidiate.

The quattordicesima follows "le analoghe norme [...] riguardanti la tredicesima"
(arts. 225, 205 c. 6, 176, 169, 78, 63); in the cooperatives "le stesse norme e
modalità previste per la 13a mensilità" (art. 190 c. 4, p. 203).

April 2026 without pay takes a twelfth off both: Confesercenti level IV,
1,292.46 x 11/12 = 1,184.76.  A leave from the 1st to the 16th leaves fourteen
days and costs the same; one to the 15th leaves fifteen: a month where the
fraction is "superiore o uguale a 15 giorni", none in the cooperatives and in the
pharmacies, "superiori a 15 giorni".
"""

from __future__ import annotations

import pytest

from tests.knowledge.italian_payroll_engine.extra_month.unpaid_period_cases import (
    HALF,
    MONTH,
    STRIKE,
    TO_THE_16TH,
    extra_months,
)


@pytest.mark.parametrize(
    ("ccnl", "level", "whole", "less", "fifteen_days_make_a_month"),
    [
        pytest.param(
            "terziario-confesercenti",
            "IV",
            ("1257.46", "1292.46"),
            ("1152.67", "1184.76"),
            True,
            marks=pytest.mark.census("terziario-confesercenti"),
            id="terziario-confesercenti",
        ),
        pytest.param(
            "terziario-confesercenti",
            "OV1",
            ("1187.00", "1220.04"),
            ("1088.08", "1118.37"),
            True,
            marks=pytest.mark.census("terziario-confesercenti"),
            id="confesercenti-operatori-di-vendita",
        ),
        pytest.param(
            "dmo-federdistribuzione",
            "IV",
            ("1257.46", "1292.46"),
            ("1152.67", "1184.76"),
            True,
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-federdistribuzione",
        ),
        pytest.param(
            "dmo-federdistribuzione",
            "OV1",
            ("1187.00", "1220.04"),
            ("1088.08", "1118.37"),
            True,
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-operatori-di-vendita",
        ),
        pytest.param(
            "ced-assoced",
            "4",
            ("1774.51", "1774.51"),
            ("1626.63", "1626.63"),
            True,
            marks=pytest.mark.census("ced-assoced"),
            id="ced-assoced",
        ),
        pytest.param(
            "agenti-immobiliari-fiaip",
            "IV",
            ("1782.68", "1782.68"),
            ("1634.12", "1634.12"),
            True,
            marks=pytest.mark.census("agenti-immobiliari-fiaip"),
            id="agenti-immobiliari-fiaip",
        ),
        pytest.param(
            "ortofrutticoli-agrumari",
            "4",
            ("1750.01", "1750.01"),
            ("1604.18", "1604.18"),
            True,
            marks=pytest.mark.census("ortofrutticoli-agrumari"),
            id="ortofrutticoli-agrumari",
        ),
        pytest.param(
            "distribuzione-cooperativa-ancc",
            "4",
            ("1236.43", "1271.43"),
            ("1133.39", "1165.48"),
            False,
            marks=pytest.mark.census("distribuzione-cooperativa-ancc"),
            id="distribuzione-cooperativa-ancc",
        ),
        pytest.param(
            "farmacie-private-h121",
            "4",
            ("1017.02", "1017.02"),
            ("932.27", "932.27"),
            False,
            marks=pytest.mark.census("farmacie-private-h121"),
            id="farmacie-private-h121",
        ),
        pytest.param(
            "farmacie-rurali-sussidiate-h121",
            "4",
            ("976.33", "976.33"),
            ("894.97", "894.97"),
            False,
            marks=pytest.mark.census("farmacie-rurali-sussidiate-h121"),
            id="farmacie-rurali-sussidiate-h121",
        ),
    ],
)
def test_a_month_without_pay_is_a_twelfth_less(
    ccnl: str,
    level: str,
    whole: tuple[str, str],
    less: tuple[str, str],
    *,
    fifteen_days_make_a_month: bool,
) -> None:
    """The caller states the absence alone, the clause takes its days off."""
    assert extra_months(ccnl, level) == whole
    assert extra_months(ccnl, level, STRIKE) == whole
    assert extra_months(ccnl, level, MONTH) == less
    assert extra_months(ccnl, level, TO_THE_16TH) == less
    assert extra_months(ccnl, level, HALF) == (
        whole if fifteen_days_make_a_month else less
    )
