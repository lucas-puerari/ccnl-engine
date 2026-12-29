"""Metalmeccanica artigianato, arts. 62 and 67 (EBNA print of 2026).

- Operai (art. 62, PDF p. 192), either party, any day, up to 5 years, over
  5 and up to 10, over 10: levels 5-6 20, 25, 30 calendar days; 3-4 and 2
  bis 25, 30, 35, from 1 March 2025;
- impiegati (art. 67, p. 202), from the middle or the end of the month:
  categories 1-2 1 and a half, 2, 2 and a half months; 3 to 6 1, 1 and a
  half, 2; the quadri of 1Q as the impiegati of level 1 (p. 120).

By hand, level 4 hired on 1 June 2025, act of 10 March 2026: 1656.98 x 13 /
12 = 1795.0617 a month;

- operaio: 25 / 30 = 1495.88, from 11 March to 4 April;
- impiegato: one month, 1795.06, from 16 March to 15 April.

Art. 36 (p. 170): the dismissals "senza preavviso".  Art. 40 (p. 172): a
dismissal for bankruptcy or closure keeps "il diritto al preavviso".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import DismissalGround
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
    tfr_quota,
)

_ID = "metalmeccanico-artigianato"
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_BOTH = pytest.mark.parametrize(
    "cause",
    [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION],
    ids=["dismissal", "resignation"],
)
_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)


def _table(
    levels: tuple[str, ...], category: WorkerCategory, cause: TerminationCause
) -> dict[str, tuple[tuple[int, int] | None, ...]]:
    return {
        lv: tuple(length(_ID, lv, m, category, cause) for m in (60, 120, 121))
        for lv in levels
    }


@pytest.mark.census("metalmeccanico-artigianato")
@_BOTH
def test_the_days_of_the_operai(cause: TerminationCause) -> None:
    """Art. 62, with the sentence on the 2 bis."""
    low, high = ((0, 20), (0, 25), (0, 30)), ((0, 25), (0, 30), (0, 35))

    assert _table(("6", "5", "4", "3", "2bis"), _OP, cause) == {
        "6": low,
        "5": low,
        "4": high,
        "3": high,
        "2bis": high,
    }


@pytest.mark.census("metalmeccanico-artigianato")
@_BOTH
def test_the_impiegati_of_categories_1_and_2(cause: TerminationCause) -> None:
    """Art. 67, first column; the quadro follows level 1."""
    months = ((1, 15), (2, 0), (2, 15))

    assert _table(("1", "2"), _IM, cause) == {"1": months, "2": months}
    assert _table(("1Q",), WorkerCategory.QUADRO, cause) == {"1Q": months}


@pytest.mark.census("metalmeccanico-artigianato")
@_BOTH
def test_the_impiegati_of_categories_3_to_6(cause: TerminationCause) -> None:
    """Art. 67, second column."""
    levels = ("3", "4", "5", "6")

    assert _table(levels, _IM, cause) == dict.fromkeys(
        levels, ((1, 0), (1, 15), (2, 0))
    )


def test_what_the_articles_do_not_name() -> None:
    """No operaio of level 2, no impiegato of 2 bis, no act before March 2025."""
    assert length(_ID, "2", 12, _OP) is None
    assert length(_ID, "2bis", 12, _IM) is None
    assert length(_ID, "4", 12, _OP, received_on=date(2025, 2, 28)) is None


def _leaver(category: WorkerCategory) -> Leaver:
    return Leaver(_ID, "4", _HIRED, category, subsector="metalmeccanica")


def test_the_sector_is_asked() -> None:
    """Odontotecnica and Restauro have a notice of their own."""
    result = terminate(Leaver(_ID, "4", _HIRED, _OP), _ACT)

    assert "notice_regime_unknown" in {issue.code for issue in result.issues}


@pytest.mark.census("metalmeccanico-artigianato")
@pytest.mark.parametrize(
    ("category", "amount", "first", "last"),
    [
        (_OP, "1495.88", "2026-03-11", "2026-04-04"),
        (_IM, "1795.06", "2026-03-16", "2026-04-15"),
    ],
    ids=["operaio", "impiegato"],
)
def test_the_indemnity(
    category: WorkerCategory, amount: str, first: str, last: str
) -> None:
    """The operaio from any day, the impiegato from the 16th."""
    due = decision(terminate(_leaver(category), _ACT), "notice_indemnity_due")

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == first
    assert due.inputs["notice_last_day"] == last


@pytest.mark.census("metalmeccanico-artigianato")
def test_a_dismissal_for_the_faults_of_art_36_owes_none() -> None:
    """The just cause leaves no indemnity."""
    result = terminate(_leaver(_OP), _ACT, just_cause=True)

    assert decision(result, "notice_not_owed").amount == 0
    assert not [i for i in result.pay_items if "notice" in i.item_id]


@pytest.mark.census("metalmeccanico-artigianato")
def test_a_closure_keeps_the_notice() -> None:
    """Art. 40: the ordinary 25 days, 1495.88, and the TFR."""
    result = terminate(_leaver(_OP), _ACT, ground=DismissalGround.CLOSURE)

    assert decision(result, "notice_indemnity_due").amount == Decimal("1495.88")
    assert tfr_quota(result) > 0


@pytest.mark.census("metalmeccanico-artigianato")
@pytest.mark.parametrize(
    ("category", "quota"),
    [(_OP, "-7.47"), (_IM, "123.99")],
    ids=["operaio", "impiegato"],
)
def test_the_notice_of_the_impiegati_alone_counts_in_the_tfr(
    category: WorkerCategory, quota: str
) -> None:
    """Art. 67, last sentence (PDF p. 202); art. 62 of the operai has none.

    Impiegato 1795.06 / 13.5 = 132.97 less 0.50%, 8.98; operaio only the
    0.50% of 1495.88, 7.48, a cent off by the rounding of the month.
    """
    leaver = _leaver(category)
    paid = tfr_quota(terminate(leaver, _ACT))
    worked = tfr_quota(terminate(leaver, _ACT, just_cause=True))

    assert paid - worked == Decimal(quota)
