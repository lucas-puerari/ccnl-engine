"""Polizia di Stato: stipends 2025-2027 and the allowance of every rank.

D.P.R. 226/2026 art. 2: the punto parametrale at 200.90, 205.40 and 207.51
from 2025, 2026 and 2027; Agente 21,144.73 / 21,618.35 / 21,840.43 a year
on 12 months, so 1,762.06 / 1,801.53 / 1,820.04 a month.  D.P.R. 51/2009
art. 8 c. 2: the intermediate ranks take the row of their ruolo; D.P.R.
57/2022 art. 5: 12 euro a year more for the sostituto commissario
"coordinatore", and for the assistente capo and sovrintendente capo
"coordinatore" four years after the denomination.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import _level_chain

_POLICE = load_ccnl("forze-polizia-ordinamento-civile")


@pytest.mark.census("forze-polizia-ordinamento-civile")
@pytest.mark.parametrize(
    ("day", "monthly"),
    [
        (date(2024, 12, 31), "1714.70"),
        (date(2025, 1, 1), "1762.06"),
        (date(2026, 1, 1), "1801.53"),
        (date(2027, 1, 1), "1820.04"),
    ],
)
def test_agent_stipend_by_year(day: date, monthly: str) -> None:
    """Annual stipend of the table / 12, rounded to cents."""
    level = _POLICE.level_by_code("AGENTE")
    assert level.base_salary.value_at(day) == Decimal(monthly)


def _allowance(
    code: str, months: int, started: date | None = None
) -> tuple[Decimal, tuple[str, ...]]:
    chain = _level_chain(
        _POLICE,
        _POLICE.level_by_code(code),
        0,
        frozenset(),
        date(2026, 6, 1),
        is_apprentice=False,
        seniority_months=months,
        level_started_on=started,
    )
    seniority = [
        (item.code, value)
        for item, value in chain.allowances
        if item.code != "INDENNITA_PENSIONABILE"
    ]
    assert len(chain.allowances) == len(seniority) + 1
    return (
        sum((value for _, value in seniority), Decimal(0)),
        tuple(item for item, _ in seniority),
    )


@pytest.mark.census("forze-polizia-ordinamento-civile")
@pytest.mark.parametrize(
    ("day", "amounts"),
    [
        (date(2023, 12, 31), ("571.26", "782.53", "810.72", "932.67")),
        (date(2024, 1, 1), ("608.39", "833.39", "863.42", "993.29")),
        (date(2025, 12, 31), ("608.39", "833.39", "863.42", "993.29")),
        (date(2026, 1, 1), ("617.52", "845.89", "876.37", "1008.19")),
        (date(2027, 1, 1), ("648.56", "888.42", "920.43", "1058.88")),
    ],
)
def test_pensionable_allowance_by_rank_and_date(
    day: date, amounts: tuple[str, ...]
) -> None:
    """Monthly tables, paid thirteen times and out of the buonuscita.

    D.P.R. 57/2022 art. 4 p. 36, D.P.R. 53/2025 art. 4 p. 46, D.P.R. 226/2026
    art. 4 pp. 30-31; L. 34/1984 art. 3 for the thirteenth month.
    """
    ranks = ("AGENTE", "VICE_SOV", "VICE_ISP", "COMM_CAPO")
    for rank, amount in zip(ranks, amounts, strict=True):
        (item,) = (
            a
            for a in _POLICE.level_by_code(rank).fixed_allowances
            if a.code == "INDENNITA_PENSIONABILE"
        )
        assert item.monthly.value_at(day) == Decimal(amount)
        assert item.months_per_year == 13
        assert not item.tfr_relevant


@pytest.mark.parametrize(
    ("code", "months", "amount"),
    [
        ("ASSISTENTE_CAPO_5A", 204, "121.53"),
        ("SOV_CAPO_4A", 324, "251.52"),
        ("ISP_SUP_8A", 384, "294.25"),
        ("SOST_COMM", 204, "152.45"),
        ("SOST_COMM_COORD", 204, "153.45"),
        ("SOST_COMM_COORD", 324, "256.88"),
        ("SOST_COMM_COORD", 384, "295.25"),
        ("ASSISTENTE_CAPO_COORD", 192, "0"),
    ],
)
def test_rank_takes_the_row_of_its_ruolo(code: str, months: int, amount: str) -> None:
    """The coordinatore of the ispettori row adds 12 a year.

    (1829.40 + 12) / 12 = 153.45; (3070.50 + 12) / 12 = 256.88;
    (3531.03 + 12) / 12 = 295.25.
    """
    assert _allowance(code, months)[0] == Decimal(amount)


@pytest.mark.census("forze-polizia-ordinamento-civile")
@pytest.mark.parametrize(
    ("started", "amount"),
    [(None, "245.82"), (date(2022, 6, 2), "245.82"), (date(2022, 6, 1), "246.82")],
)
def test_coordinator_increment_after_four_years(
    started: date | None, amount: str
) -> None:
    """At 27 years 2949.83 / 12 = 245.82, plus 12 / 12 = 1.00 from 48 months."""
    total, items = _allowance("ASSISTENTE_CAPO_COORD", 330, started)
    assert total == Decimal(amount)
    assert ("ASSEGNO_FUNZIONALE_COORD" in items) is (amount == "246.82")
