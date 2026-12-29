"""Tessile SMI: the notice of the renewal of 11 November 2024 (PDF pp. 34-35).

One table for every worker from 1 January 2025, in place of arts. 96, 104
and 114 of 2022, up to 5 years, from 5 to 10, over 10:

- levels 8-7 2, 3, 4 months; 6-5 1 and a half, 2, 3; 4-3 3 weeks, 1 month,
  1 and a half; 2 2 weeks, 3 weeks, 1 month; level 1 one week.

"Le suddivisioni super [...] non sono autonomi livelli" (art. 52 A of 2022,
p. 70): 3S and 2S take the terms of 3 and 2.  By hand, 3S hired on 1 June
2025: 1894.94 x 13 / 12 = 2052.8517 a month; a dismissal of 10 March 2026
owes 21 days, 1437.00, from the 11th to the 31st.

Art. 29 (p. 10): a fixed-term worker who resigns before the term owes half;
21 days are 10, "dalla data della ricevuta di invio", so the act of the
10th leaves nine: 1853.17 x 13 / 12 = 2007.6008, x 9 / 30 = 602.28.

Art. 62 (p. 19): the sick worker is not "in preavviso di licenziamento".
Art. 31 B of 2022 (p. 47): 15 days at the end of an apprenticeship.  Art. 47
of 2022 (p. 68): a resignation for pay late by more than 15 days gives the
worker the indemnity.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import FixedTerm, TerminationCause, WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    length,
    terminate,
    tfr_quota,
)

_ID = "tessile-smi"
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_ACT = date(2026, 3, 10)
_OPERAIO = Leaver(_ID, "3S", date(2025, 6, 1), WorkerCategory.OPERAIO)
_WEEKS = ((0, 14), (0, 21), (1, 0))
_MIDDLE = ((0, 21), (1, 0), (1, 15))
_TABLE = {
    "8": ((2, 0), (3, 0), (4, 0)),
    "7": ((2, 0), (3, 0), (4, 0)),
    "6": ((1, 15), (2, 0), (3, 0)),
    "5": ((1, 15), (2, 0), (3, 0)),
    "4": _MIDDLE,
    "3S": _MIDDLE,
    "3": _MIDDLE,
    "2S": _WEEKS,
    "2": _WEEKS,
    "1": ((0, 7), (0, 7), (0, 7)),
}


@pytest.mark.census("tessile-smi")
@pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
@pytest.mark.parametrize(
    "category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO], ids=str
)
def test_one_table_for_every_worker(
    cause: TerminationCause, category: WorkerCategory
) -> None:
    """Each cell, the same for operai and impiegati and for either party."""
    got = {
        lv: tuple(length(_ID, lv, m, category, cause) for m in (60, 120, 121))
        for lv in _TABLE
    }

    assert got == _TABLE


def test_the_table_starts_in_2025() -> None:
    """An act of 2024 fell under arts. 96, 104 and 114, not encoded."""
    assert length(_ID, "4", 12, received_on=date(2024, 12, 31)) is None


@pytest.mark.census("tessile-smi")
def test_an_operaio_of_3s_is_paid_three_weeks() -> None:
    """Twenty-one thirtieths of the month, from the day after the act."""
    result = terminate(_OPERAIO, _ACT)
    due = decision(result, "notice_indemnity_due")

    assert due.amount == Decimal("1437.00")
    assert due.inputs["notice_first_day"] == "2026-03-11"
    assert due.inputs["notice_last_day"] == "2026-03-31"


def test_the_indemnity_is_in_the_tfr_base() -> None:
    """The quota grows by 1437.00 / 13.5, 106.44, less 0.50%, 7.19."""
    grown = tfr_quota(terminate(_OPERAIO, _ACT)) - tfr_quota(
        terminate(_OPERAIO, _ACT, just_cause=True)
    )

    assert abs(grown - Decimal("99.25")) <= Decimal("0.02")


@pytest.mark.census("tessile-smi")
def test_the_half_table_of_the_fixed_terms() -> None:
    """Each cell halved, a half day dropped, a half month 15 days."""
    work = load_ccnl(_ID).work_rules
    assert work is not None
    assert work.notice is not None
    early = work.notice.fixed_term_resignation
    assert early is not None
    got = {
        (level, band.up_to_months): (band.months, band.days)
        for band in early.bands
        for level in band.levels
    }

    high, middle = ((1, 0), (1, 15), (2, 0)), ((0, 22), (1, 0), (1, 15))
    low, last = ((0, 10), (0, 15), (0, 22)), ((0, 7), (0, 10), (0, 15))
    rows = {
        "8": high,
        "7": high,
        "6": middle,
        "5": middle,
        "4": low,
        "3S": low,
        "3": low,
        "2S": last,
        "2": last,
    }
    assert got == {
        **{
            (level, ceiling): cell
            for level, cells in rows.items()
            for ceiling, cell in zip((60, 120, None), cells, strict=True)
        },
        ("1", None): (0, 3),
    }


@pytest.mark.census("tessile-smi")
def test_an_early_resignation_of_a_fixed_term_owes_half() -> None:
    """Ten days from the day of the act, nine of them not worked."""
    term = FixedTerm(renewals=0, term_ends_on=date(2026, 9, 30))
    worker = Leaver(_ID, "3", date(2025, 6, 1), WorkerCategory.OPERAIO, term)

    owed = decision(terminate(worker, _ACT, _R), "notice_withheld_from_worker")

    assert owed.amount == Decimal("602.28")
    assert owed.inputs["unworked_days"] == "9"


def test_the_sickness_moves_the_notice_of_a_dismissal() -> None:
    """Sick from 11 to 20 March: the 21 days run from the 21st to 10 April."""
    sick = SicknessEpisode(
        episode_id="march",
        started_on=date(2026, 3, 11),
        ended_on=date(2026, 3, 20),
    )
    due = decision(
        terminate(_OPERAIO, _ACT, ended=date(2026, 3, 31), sickness=(sick,)),
        "notice_indemnity_due",
    )

    assert due.inputs["notice_last_day"] == "2026-04-10"
    assert due.inputs["unworked_days"] == "10"


@pytest.mark.census("tessile-smi")
def test_the_end_of_an_apprenticeship_takes_fifteen_days() -> None:
    """Fifteen days from the end of the training, 1 to 15 April."""
    end = date(2026, 3, 31)
    worker = Leaver(
        _ID,
        "4",
        date(2023, 4, 1),
        WorkerCategory.OPERAIO,
        replace(apprentice_until(end), track="prof_L4"),
    )

    due = decision(terminate(worker, _ACT, ended=end), "notice_indemnity_due")

    assert due.inputs["unworked_days"] == "15"
    assert due.inputs["notice_last_day"] == "2026-04-15"


@pytest.mark.census("tessile-smi")
def test_a_resignation_for_late_pay_is_paid_the_notice() -> None:
    """Art. 47: the just cause gives the worker the indemnity of a dismissal."""
    due = decision(
        terminate(_OPERAIO, _ACT, _R, just_cause=True), "notice_indemnity_due"
    )

    assert due.amount == Decimal("1437.00")
