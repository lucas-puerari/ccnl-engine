"""Artisan food crafts, levels 1S to 6 of the alimentazione-panificazione agreement.

Signed text of 6 June 2024, Part I, PDF pages of the FLAI print.

- Art. 32 (pp. 73-75): the pay of the settore alimentare, last tranche 1 April 2026.
- Art. 34 (p. 80): five scatti every two years, 33.57 (1S) to 14.46 (6), "dal 1°
  giorno del mese immediatamente successivo".
- Art. 65 (p. 130): "una indennità di funzione di Euro 36,15 con assorbimento del
  superminimo individuale fino a concorrenza del 50% di tale importo".
- Art. 58 (pp. 112-113): apprentices, 1° group (1S, 1) 70 70 75 75 84 84 84 91 91 100;
  2° (2 to 4) 70 70 75 75 90 95 95 95 100 100; 3° (5) 70 70 75 95 95 95 100; office
  staff in 36 months, 2° group 70 70 75 75 90 95.
- Art. 56 (p. 106): notice, 1S 120 days, 1 90, 2 and 3 45, 4 30, 5 15 (impiegati 30).
- Art. 24 (p. 63): "lavoro straordinario diurno 30%".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import NoticeIndemnityEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    IndividualElement,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_FOOD = "alimentazione"
_LAST = date(2026, 5, 31)


def _may(
    level: str,
    *events: WorkEvent,
    category: WorkerCategory = _O,
    hired: date = date(2020, 1, 1),
    ended: date | None = None,
    subsector: str | None = _FOOD,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    return run(
        "regular",
        5,
        ccnl="panificazione-artigianato-confartigianato",
        hired=hired,
        ended=ended,
        events=events,
        employment={"level_code": level, "category": category} | worker,
        employer={"subsector": subsector},
    )


@pytest.mark.parametrize(
    ("level", "category", "pay"),
    [
        pytest.param("1S", _I, "2607.27", id="1S"),
        pytest.param("1", _I, "2337.24", id="1"),
        pytest.param("2", _O, "2134.59", id="2"),
        pytest.param("3A", _O, "1984.92", id="3A"),
        pytest.param("3", _O, "1873.23", id="3"),
        pytest.param("4", _O, "1794.52", id="4"),
        pytest.param("5", _O, "1709.44", id="5"),
        pytest.param("6", _O, "1597.79", id="6"),
    ],
)
def test_the_pay_of_the_level(level: str, category: WorkerCategory, pay: str) -> None:
    """The table of p. 75 and three scatti of who was hired on 1 January 2020.

    3A: 1,919.85 + 3 x 21.69; 4: 1,741.84 + 3 x 17.56; 1S: 2,506.56 + 3 x 33.57.
    """
    assert _may(level, category=category).period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("own", "allowance"),
    [
        pytest.param("0", "36.15", id="no-superminimo"),
        pytest.param("100", "18.08", id="superminimo-100"),
    ],
)
def test_the_allowance_of_a_quadro(own: str, allowance: str) -> None:
    """36.15 a month; an absorbable superminimo takes half, 18.075 left."""
    elements = (
        (
            IndividualElement(
                "superminimo", Decimal(own), absorbable=True, as_of=date(2026, 5, 1)
            ),
        )
        if Decimal(own)
        else ()
    )
    result = _may("1S", category=WorkerCategory.QUADRO, individual_elements=elements)

    assert amounts(result, "allowance_INDENNITA_FUNZIONE") == [Decimal(allowance)]


@pytest.mark.parametrize(
    ("level", "track", "elapsed", "category", "pay"),
    [
        # 84% of 2,250.48; 75%, 90% and 95% of 1,741.84, then the cap x 0.9081/0.9416.
        pytest.param("1", "gruppo_1", 38, _O, "1890.40", id="group-1"),
        pytest.param("4", "gruppo_2", 20, _O, "1306.38", id="group-2-year-two"),
        pytest.param("4", "gruppo_2", 26, _O, "1567.66", id="group-2"),
        pytest.param("4", "gruppo_2", 44, _O, "1654.75", id="group-2-year-four"),
        pytest.param("4", "gruppo_2", 50, _O, "1679.87", id="group-2-capped"),
        pytest.param("5", "gruppo_3", 20, _O, "1578.34", id="group-3"),
        pytest.param("4", "impiegati_gruppo_2", 32, _I, "1654.75", id="office-2"),
    ],
)
def test_the_share_of_an_apprentice(
    level: str, track: str, elapsed: int, category: WorkerCategory, pay: str
) -> None:
    """Hired this month, the earlier months of training done elsewhere: no scatto."""
    contract = Apprentice(elapsed, f"{_FOOD}_{track}")
    result = _may(
        level, category=category, hired=date(2026, 5, 1), contract_type=contract
    )

    assert result.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("level", "category", "subsector", "indemnity"),
    [
        # Days / 30 of the pay with three scatti, and a twelfth for the thirteenth.
        pytest.param("1S", _I, _FOOD, "11298.17", id="1S-impiegato"),
        pytest.param("4", _O, _FOOD, "1944.06", id="4-operaio"),
        pytest.param("5", _O, _FOOD, "925.95", id="5-operaio"),
        pytest.param("5", _I, _FOOD, "1851.89", id="5-impiegato"),
        # A bakery that states no sub-sector: 15 days of 1,675.99 + 3 x 16.01.
        pytest.param("B3", _O, None, "933.84", id="bakery"),
    ],
)
def test_the_notice_indemnity(
    level: str, category: WorkerCategory, subsector: str | None, indemnity: str
) -> None:
    """2,607.27 x 4 x 13/12; 1,794.52 x 13/12; 1,709.44 x 13/12, or half of it."""
    unworked = NoticeIndemnityEvent(_LAST, withheld_from_worker=True)
    result = _may(
        level,
        unworked,
        category=category,
        ended=_LAST,
        subsector=subsector,
        full_time_week_days=5,
    )

    assert [
        d.amount for d in result.decisions if d.reason_code == "notice_indemnity_due"
    ] == [Decimal(indemnity)]


def test_two_hours_of_overtime_at_a_stated_hour() -> None:
    """Art. 24: 30%.  1,794.52 / 173 = 10.3729 an hour: 20.7458 x 1.3 = 26.97.

    The data holds a base no second reader has verified: the hour is stated.
    """
    day, hours = date(2026, 5, 5), Decimal(2)
    stated = OvertimeEvent(day, hours, hourly_rate=Decimal("10.3729"))

    assert amounts(_may("4", stated), "2026-05-regular_evt0") == [Decimal("26.97")]
    with pytest.raises(MissingRuleError, match="no verified hourly base"):
        _may("4", OvertimeEvent(day, hours))


def test_a_food_level_needs_the_sub_sector() -> None:
    """A run that states no sub-sector is a bakery, which has no level 4."""
    with pytest.raises(InvalidInputError, match="alimentazione"):
        _may("4", subsector=None)


@pytest.mark.parametrize(
    ("level", "element"),
    [
        pytest.param("1S", "144.30", id="1S"),
        pytest.param("1", "115.44", id="1"),
        pytest.param("2", "94.35", id="2"),
        pytest.param("3A", "81.03", id="3A"),
        pytest.param("3", "68.82", id="3"),
        pytest.param("4", "61.05", id="4"),
        pytest.param("5", "53.28", id="5"),
        pytest.param("6", "42.18", id="6"),
    ],
)
def test_the_regional_element_of_veneto(level: str, element: str) -> None:
    """CCRL Veneto of 26 January 2026, art. 24 A (p. 16), and 0.44 of E.R.R."""
    verona = _veneto("IT-VR", level)

    assert amounts(verona, "allowance_ert_veneto") == [Decimal(element)]
    assert amounts(verona, "allowance_err_veneto") == [Decimal("0.44")]
    assert amounts(_veneto("IT-MI", level), "allowance_er") == []


def test_an_unstated_province_gives_a_notice_that_does_not_block() -> None:
    """The element is left out and the run names the place of work it needs."""
    result = _veneto(None, "4")
    (issue,) = [i for i in result.issues if i.code == "work_province_unknown"]

    assert amounts(result, "allowance_er") == []
    assert not issue.blocks
    assert "ert_veneto" in issue.message


def _veneto(province: str | None, level: str) -> PeriodResult:
    return run(
        "regular",
        5,
        ccnl="panificazione-artigianato-confartigianato",
        hired=date(2026, 1, 1),
        employment={"level_code": level, "category": WorkerCategory.OPERAIO},
        employer={"subsector": "alimentazione"},
        facts={"work_province": province},
    )
