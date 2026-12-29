"""Area comunicazione art. 36: the pay of the apprentices, group by group.

- Points 6 and 7 of the renewal of 18 November 2024 (PDF pp. 7-9): the share of
  the pay of the level, for each group and semester; the longest duration of each.
- Point 7 (p. 8): "La retribuzione dell'apprendista non potrà superare - per
  effetto delle minori trattenute contributive - la retribuzione netta del
  lavoratore non apprendista di analogo livello; la stessa regola si applica al
  lavoratore ex apprendista che continui a godere del più favorevole regime
  contributivo per il periodo successivo alla qualificazione."
- The tracks of who was hired before the renewal of 16 May 2022 keep the shares of
  the text of 27 February 2018 (PDF p. 35).

Pay of March 2026: 5, 1,581.74; 5 bis, 1,654.35; 4, 1,808.56; 3, 1,949.12.  The
worker pays INPS 9.19% and the apprentice 5.84%: the cap is the pay of the level
times (1 - 9.19%) / (1 - 5.84%).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan, issues
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_ONE, _TWO = "artigiane_gruppo_1", "artigiane_gruppo_2"
_THREE = "artigiane_gruppo_3"
_THREE_YEARS, _TWO_YEARS = f"{_TWO}_figure_3_anni", f"{_THREE}_figure_2_anni"
_OFFICE, _PMI = "impiegati_amministrativi", "pmi"
_CATEGORY = {_OFFICE: WorkerCategory.IMPIEGATO}


def _pay(track: str, level: str, elapsed: int) -> Decimal:
    years, month = divmod(2026 * 12 + 2 - elapsed, 12)
    result = artisan(
        level=level,
        hired=date(years, month + 1, 1),
        category=_CATEGORY.get(track, WorkerCategory.OPERAIO),
        contract_type=Apprentice(
            months_elapsed=elapsed, track=track, hired_on_unemployment_benefit=False
        ),
    )
    return amounts(result, "base_salary")[0]


@pytest.mark.parametrize(
    ("track", "level", "elapsed", "pay"),
    [
        pytest.param(_ONE, "3", 0, "1169.47", id="one-first-year-60"),
        pytest.param(_ONE, "3", 12, "1364.38", id="one-second-year-70"),
        pytest.param(_ONE, "3", 24, "1656.75", id="one-third-year-85"),
        pytest.param(_ONE, "3", 36, "1754.21", id="one-fourth-year-90"),
        pytest.param(_ONE, "3", 48, "1879.77", id="one-fifth-year-capped"),
        pytest.param(_TWO, "4", 0, "1085.14", id="two-first-year-60"),
        pytest.param(_TWO, "4", 12, "1265.99", id="two-second-year-70"),
        pytest.param(_TWO, "4", 24, "1537.28", id="two-third-year-85"),
        pytest.param(_TWO, "4", 36, "1627.70", id="two-fourth-year-90"),
        pytest.param(_TWO, "4", 48, "1744.22", id="two-fifth-year-capped"),
        pytest.param(_THREE_YEARS, "5bis", 0, "992.61", id="three-years-60"),
        pytest.param(_THREE_YEARS, "5bis", 12, "1240.76", id="three-years-75"),
        pytest.param(_THREE_YEARS, "5bis", 24, "1488.92", id="three-years-90"),
        pytest.param(_THREE, "5", 0, "949.04", id="three-first-year-60"),
        pytest.param(_THREE, "5", 12, "1107.22", id="three-second-year-70"),
        pytest.param(_THREE, "5", 24, "1423.57", id="three-third-year-90"),
        pytest.param(_THREE, "5", 36, "1525.47", id="three-fourth-year-capped"),
        pytest.param(_TWO_YEARS, "5", 0, "949.04", id="two-years-60"),
        pytest.param(_TWO_YEARS, "5", 18, "1502.65", id="two-years-95"),
        pytest.param(_OFFICE, "4", 0, "1085.14", id="office-first-year-60"),
        pytest.param(_OFFICE, "4", 12, "1265.99", id="office-second-year-70"),
        pytest.param(_OFFICE, "4", 24, "1627.70", id="office-third-year-90"),
        pytest.param(_PMI, "4", 0, "1085.14", id="pmi-first-year-60"),
        pytest.param(_PMI, "4", 12, "1446.85", id="pmi-second-year-80"),
        pytest.param(_PMI, "4", 24, "1627.70", id="pmi-third-year-90"),
        pytest.param(f"{_TWO}_previgente_2018", "4", 12, "1356.42", id="2018-text-75"),
    ],
)
def test_the_share_of_the_level(track: str, level: str, elapsed: int, pay: str) -> None:
    """The month after ``elapsed`` months of the training."""
    assert _pay(track, level, elapsed) == Decimal(pay)


@pytest.mark.parametrize(
    ("track", "level", "months", "capped", "whole"),
    [
        pytest.param(_ONE, "3", 60, "1879.77", "1949.12", id="one-five-years"),
        pytest.param(_TWO, "4", 60, "1744.22", "1808.56", id="two-five-years"),
        pytest.param(_THREE_YEARS, "5bis", 36, "1595.49", "1654.35", id="three-years"),
        pytest.param(_THREE, "5", 48, "1525.47", "1581.74", id="three-four-years"),
        pytest.param(_TWO_YEARS, "5", 24, "1525.47", "1581.74", id="two-years"),
        pytest.param(_OFFICE, "4", 36, "1744.22", "1808.56", id="office-three-years"),
        pytest.param(_PMI, "4", 36, "1744.22", "1808.56", id="pmi-three-years"),
    ],
)
def test_the_worker_kept_on(
    track: str, level: str, months: int, capped: str, whole: str
) -> None:
    """The pay of the level, within the net pay while the lower INPS rate lasts.

    The rate of the apprentice goes on for twelve months after the training
    (D.Lgs. 81/2015 art. 47 c. 7): then the pay is whole.
    """
    paid = [_pay(track, level, m) for m in (months, months + 11, months + 12)]

    assert paid == [Decimal(capped), Decimal(capped), Decimal(whole)]


def test_the_month_the_training_ends_inside() -> None:
    """Hired on 10 March 2023 for three years: 90% up to 9 March 2026.

    Six working days of twenty-two at 1,488.92 and sixteen at 1,595.49.
    """
    result = artisan(
        level="5bis",
        hired=date(2023, 3, 10),
        contract_type=Apprentice(
            months_elapsed=36, track=_THREE_YEARS, hired_on_unemployment_benefit=False
        ),
    )

    assert amounts(result, "base_salary") == [Decimal("1566.43")]


@pytest.mark.parametrize(
    ("on_benefit", "pay", "asked"),
    [(None, "1744.22", True), (False, "1744.22", False), (True, "1808.56", False)],
    ids=["unstated", "no", "yes"],
)
def test_the_hire_of_the_worker_kept_on(
    on_benefit: bool | None, pay: str, *, asked: bool
) -> None:
    """Who was hired on an unemployment benefit has the whole rate at once.

    D.Lgs. 81/2015 art. 47 c. 4: no lower rate, so no cap.  The run asks for it.
    """
    result = artisan(
        hired=date(2021, 3, 1),
        contract_type=Apprentice(
            months_elapsed=60, track=_TWO, hired_on_unemployment_benefit=on_benefit
        ),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]
    assert ("apprentice_benefit_hire_unknown" in issues(result)) is asked
