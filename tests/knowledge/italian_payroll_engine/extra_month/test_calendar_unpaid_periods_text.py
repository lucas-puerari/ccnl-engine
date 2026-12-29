"""Pubblici esercizi, shops and offices: the extra months and the unpaid periods.

- FIPE and collective catering, text of 8 February 2018, art. 183 c. 3 (PDF p.
  128): "saranno detratti i ratei relativi ai periodi di assenza dal lavoro non
  retribuiti"; art. 184 c. 5 for the quattordicesima.  The fractions of month
  add up, a rateo every thirty calendar days and one for a rest of fifteen or
  more (art. 183 c. 2, p. 127).
- Terziario Confcommercio, text of 2026, art. 224 (PDF p. 232): "saranno detratti
  i ratei relativi ai periodi in cui non sia stata corrisposta dal datore di
  lavoro la retribuzione"; art. 225 (p. 233) sends the quattordicesima there.
  Fifteen days make the month (art. 208, p. 222).
- Studi professionali, text of 16 February 2024, art. 142 (PDF p. 74), the same
  words, art. 143 for the quattordicesima and fifteen days (art. 130, p. 68).

April 2026 without pay takes a twelfth off both: FIPE level 4, 1,692.69,
1,551.63; the canteens 1,652.69 in June and 1,692.69, 1,514.97 and 1,551.63;
Commercio level 4, 1,257.46 and 1,292.46,
1,152.67 and 1,184.76, operatori di vendita 1,187.00 and 1,220.04, 1,088.08 and
1,118.37; Studi level 4, 1,595.42 and 1,614.12, 1,462.47 and 1,479.61.  So does a
leave from the 1st to the 16th, which leaves fourteen days; one to the 15th
does not.  From 16 April to 16 May fifteen days are left in each month: two
twelfths where the month counts alone, one where the thirty days add up.

Who leaves a FIPE firm on 31 May 2026, hired in January, has 5/12, 688.62; with
fifteen days left in April and in May 4/12, 550.90.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.extra_month.unpaid_period_cases import (
    EARLY_MAY,
    HALF,
    LATE_APRIL,
    MONTH,
    STRIKE,
    TO_THE_16TH,
    extra_months,
    last_ratei,
)

_FIPE = "pubblici-esercizi-fipe-angem"
_CANTEENS = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
_SHOPS = "commercio-confcommercio"
_OFFICES = "studi-professionali-confprofessioni"


@pytest.mark.parametrize(
    ("ccnl", "level", "whole", "less"),
    [
        pytest.param(
            _FIPE,
            "4",
            ("1692.69", "1692.69"),
            ("1551.63", "1551.63"),
            marks=pytest.mark.census("pubblici-esercizi-fipe-angem"),
            id=_FIPE,
        ),
        pytest.param(
            _CANTEENS,
            "4",
            ("1652.69", "1692.69"),
            ("1514.97", "1551.63"),
            marks=pytest.mark.census(
                "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
            ),
            id=_CANTEENS,
        ),
        pytest.param(
            _SHOPS,
            "4",
            ("1257.46", "1292.46"),
            ("1152.67", "1184.76"),
            marks=pytest.mark.census("commercio-confcommercio"),
            id=_SHOPS,
        ),
        pytest.param(
            _SHOPS,
            "OV1",
            ("1187.00", "1220.04"),
            ("1088.08", "1118.37"),
            marks=pytest.mark.census("commercio-confcommercio"),
            id="operatori-di-vendita",
        ),
        pytest.param(
            _OFFICES,
            "4",
            ("1595.42", "1614.12"),
            ("1462.47", "1479.61"),
            marks=pytest.mark.census("studi-professionali-confprofessioni"),
            id=_OFFICES,
        ),
    ],
)
def test_a_month_with_fewer_than_fifteen_days_paid_is_lost(
    ccnl: str, level: str, whole: tuple[str, str], less: tuple[str, str]
) -> None:
    """The caller states the absence alone, the clause takes its days off."""
    assert extra_months(ccnl, level, MONTH) == less
    assert extra_months(ccnl, level, TO_THE_16TH) == less
    assert extra_months(ccnl, level, HALF) == whole
    assert extra_months(ccnl, level, STRIKE) == whole


@pytest.mark.parametrize(
    ("ccnl", "amounts"),
    [
        pytest.param(
            _FIPE,
            ("1551.63", "1551.63"),
            marks=pytest.mark.census("pubblici-esercizi-fipe-angem"),
            id=_FIPE,
        ),
        pytest.param(
            _CANTEENS,
            ("1514.97", "1551.63"),
            marks=pytest.mark.census(
                "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
            ),
            id=_CANTEENS,
        ),
        pytest.param(
            _SHOPS,
            ("1257.46", "1292.46"),
            marks=pytest.mark.census("commercio-confcommercio"),
            id=_SHOPS,
        ),
        pytest.param(
            _OFFICES,
            ("1595.42", "1614.12"),
            marks=pytest.mark.census("studi-professionali-confprofessioni"),
            id=_OFFICES,
        ),
    ],
)
def test_fifteen_days_left_in_two_months(ccnl: str, amounts: tuple[str, str]) -> None:
    """Fifteen and fifteen days: thirty make one twelfth, or each month its own."""
    assert extra_months(ccnl, "4", LATE_APRIL, EARLY_MAY) == amounts


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_end_adds_up_the_days_of_two_months() -> None:
    """Months run one by one sum the days left in April with those of May."""
    both = ("thirteenth", "fourteenth")

    assert last_ratei(_FIPE) == dict.fromkeys(both, Decimal("688.62"))
    assert last_ratei(_FIPE, LATE_APRIL, EARLY_MAY) == dict.fromkeys(
        both, Decimal("550.90")
    )
