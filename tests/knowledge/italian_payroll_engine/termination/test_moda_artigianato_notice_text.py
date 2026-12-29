"""Area Tessile-Moda and Chimica-Ceramica artigiana, art. 103 (16 July 2024).

PDF pp. 121-123, page images: calendar days, either party, by sector.

- Textile, clothing, footwear, laundries: 6S 135, 6 120, 5 90 (intermedi
  75), 4 60, 3 45, 2 30, 1 10; "sarà computato agli effetti t.f.r.";
- occhialeria: 6 180, 5 105, 4 75 / operai 60, 3 60 / 45, 2 45, 1 10;
- chemicals, glass: operai 10, 15, 20 under 5 years, under 10, over (level 1
  always 10); impiegati 1-3 30, 45, 60; 4 45, 75, 90; 5-6 90, 120, 150; 7
  120, 150, 180;
- ceramics: operai the same (G always 10); impiegati G-E 30, 45, 60; D 45,
  75, 90; C-A 90, 120, 150.

By hand, hired on 1 June 2025, act of 10 March 2026, minimo x 13 / 12:

- textile level 4 1617.92, 1752.7467 a month: 60 days, 3505.49;
- occhialeria level 4 1673.65, 1813.1208: operaio 60 days, 3626.24,
  impiegato 75, 4532.80;
- chemicals level 4 1747.55, 1893.1792: operaio 10 days, 631.06, impiegato
  45, 2839.77;
- ceramics D 1621.73, 1756.8742: operaio 10 days, 585.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    length,
    terminate,
    tfr_quota,
)

_ID = "tessile-moda-artigianato-confartigianato"
_OP, _IM, _QU = (
    WorkerCategory.OPERAIO,
    WorkerCategory.IMPIEGATO,
    WorkerCategory.QUADRO,
)
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)


@_BOTH
def test_the_days_of_the_textile_area(cause: TerminationCause) -> None:
    """By level, the intermedio of the fifth apart, whatever the service."""
    for months in (1, 200):
        assert length(_ID, "6S", months, _QU, cause) == (0, 135)
        assert length(_ID, "5", months, _IM, cause) == (0, 90)
        assert length(
            _ID, "5", months, _IM, cause, roles=frozenset({"intermedio"})
        ) == (0, 75)
        for category in (_OP, _IM):
            assert {lv: length(_ID, lv, months, category, cause) for lv in "64321"} == {
                "6": (0, 120),
                "4": (0, 60),
                "3": (0, 45),
                "2": (0, 30),
                "1": (0, 10),
            }


@_BOTH
def test_the_days_of_the_occhialeria(cause: TerminationCause) -> None:
    """The two categories of the fourth and the third."""
    of = {
        category: {
            lv: length(_ID, lv, 200, category, cause, subsector="occhialeria")
            for lv in "654321"
        }
        for category in (_IM, _OP)
    }

    assert of[_IM] == dict(
        zip("654321", [(0, d) for d in (180, 105, 75, 60, 45, 10)], strict=True)
    )
    assert {lv: of[_OP][lv] for lv in "54321"} == {
        "5": None,
        "4": (0, 60),
        "3": (0, 45),
        "2": (0, 45),
        "1": (0, 10),
    }


_YOUNG, _MID, _HIGH = (30, 45, 60), (45, 75, 90), (90, 120, 150)


@_BOTH
@pytest.mark.parametrize(
    ("subsector", "flat", "operai", "impiegati"),
    [
        (
            sector,
            "1",
            ("2", "3", "4", "5", "5s", "6", "7"),
            {
                "1": _YOUNG,
                "2": _YOUNG,
                "3": _YOUNG,
                "4": _MID,
                "5": _HIGH,
                "5s": _HIGH,
                "6": _HIGH,
                "7": (120, 150, 180),
            },
        )
        for sector in ("chimica", "vetro")
    ]
    + [
        (
            "ceramica",
            "G",
            ("F", "E", "D", "C", "B", "A"),
            {
                "G": _YOUNG,
                "F": _YOUNG,
                "E": _YOUNG,
                "D": _MID,
                "C": _HIGH,
                "B": _HIGH,
                "A": _HIGH,
            },
        )
    ],
    ids=["chimica", "vetro", "ceramica"],
)
def test_the_tables_by_service(
    subsector: str,
    flat: str,
    operai: tuple[str, ...],
    impiegati: dict[str, tuple[int, int, int]],
    cause: TerminationCause,
) -> None:
    """The term changes on the day 5 and 10 years are completed."""

    def days(level: str, category: WorkerCategory) -> list[tuple[int, int] | None]:
        return [
            length(_ID, level, m, category, cause, subsector=subsector)
            for m in (59, 60, 119, 120)
        ]

    assert days(flat, _OP) == [(0, 10)] * 4
    for level in operai:
        assert days(level, _OP) == [(0, 10), (0, 15), (0, 15), (0, 20)]
    for level, (low, mid, high) in impiegati.items():
        assert days(level, _IM) == [(0, low), (0, mid), (0, mid), (0, high)]


@pytest.mark.parametrize(
    ("subsector", "level", "category", "amount", "last"),
    [
        ("tessile_abbigliamento", "4", _OP, "3505.49", "2026-05-09"),
        ("occhialeria", "4", _OP, "3626.24", "2026-05-09"),
        ("occhialeria", "4", _IM, "4532.80", "2026-05-24"),
        ("chimica", "4", _OP, "631.06", "2026-03-20"),
        ("chimica", "4", _IM, "2839.77", "2026-04-24"),
        ("ceramica", "D", _OP, "585.62", "2026-03-20"),
    ],
)
def test_the_indemnity(
    subsector: str, level: str, category: WorkerCategory, amount: str, last: str
) -> None:
    """From the day after the act, in calendar days."""
    leaver = Leaver(_ID, level, _HIRED, category, subsector=subsector)
    due = decision(terminate(leaver, _ACT), "notice_indemnity_due")

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_last_day"] == last


def test_a_sector_not_stated_is_asked() -> None:
    """Five tables: without the sector none is taken."""
    result = terminate(Leaver(_ID, "4", _HIRED, _OP), _ACT)

    assert [
        (i.code, i.fact) for i in result.issues if i.capability == "termination_notice"
    ] == [("notice_regime_unknown", "subsector")]


@pytest.mark.parametrize(
    ("subsector", "quota"),
    [("tessile_abbigliamento", "242.14"), ("chimica", "-3.15")],
)
def test_only_the_textile_area_puts_it_in_the_tfr(subsector: str, quota: str) -> None:
    """3505.49 / 13.5 = 259.67 less 0.50%, 17.53, against the 0.50% alone.

    Elsewhere no sentence puts it in: only the 0.50% of 631.06 falls on the
    quota, 3.15 between two rounded amounts.
    """
    leaver = Leaver(_ID, "4", _HIRED, _OP, subsector=subsector)
    paid = tfr_quota(terminate(leaver, _ACT))
    worked = tfr_quota(terminate(leaver, _ACT, just_cause=True))

    assert paid - worked == Decimal(quota)


def test_a_sickness_moves_the_notice_of_the_textile_area() -> None:
    """Art. 97 (p. 116): sick from 12 to 16 March, five days later, 14 May."""
    sick = SicknessEpisode("s1", date(2026, 3, 12), date(2026, 3, 16))
    leaver = Leaver(_ID, "4", _HIRED, _OP, subsector="tessile_abbigliamento")
    due = decision(
        terminate(leaver, _ACT, ended=date(2026, 3, 20), sickness=(sick,)),
        "notice_indemnity_due",
    )

    assert due.inputs["notice_last_day"] == "2026-05-14"


@pytest.mark.parametrize(
    ("subsector", "last"),
    [("tessile_abbigliamento", "2026-05-04"), ("occhialeria", "2026-03-30")],
)
def test_the_end_of_an_apprenticeship(subsector: str, last: str) -> None:
    """From 21 March: the 45 days of level 3, the 10 of the apprendisti."""
    end = date(2026, 3, 20)
    leaver = Leaver(
        _ID,
        "3",
        date(2023, 3, 21),
        _OP,
        apprentice_until(end),
        subsector=subsector,
    )
    due = decision(terminate(leaver, _ACT, ended=end), "notice_indemnity_due")

    assert due.inputs["notice_first_day"] == "2026-03-21"
    assert due.inputs["notice_last_day"] == last
