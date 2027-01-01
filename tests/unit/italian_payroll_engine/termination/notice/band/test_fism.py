"""FISM: the notice of an intermittent worker, of a death, in working days.

Annex 4 item 13: "qualora il lavoratore venga licenziato per giustificato motivo
soggettivo o oggettivo, ha diritto ad un periodo di preavviso retribuito di durata
pari al 10% della prestazione lavorativa effettuata nell'ultimo anno solare".  Level
VI: 1,659.55 / 139 x 13 / 12 = 12.934143 an hour.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.services import _band
from italian_payroll_engine.termination.notice.week.rules import week_issues
from tests.unit.italian_payroll_engine.termination.notice.test_worker import _terms

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_ACT = date(2026, 3, 31)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "months"),
    [
        ("scuole-materne-fism", "VI", 2),
        ("scuole-materne-fism", "VII", 3),
        ("poste-italiane-k700", "D", 2),
    ],
)
def test_the_band_of_a_death(ccnl_id: str, level: str, months: int) -> None:
    """The two months of art. 90, else the band of the dismissal."""
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    terms = _terms(rules=work.notice, level=level, roles=frozenset())
    band = _band(NoticeIndemnityEvent(_ACT), terms, TerminationCause.DEATH)

    assert isinstance(band, tuple)
    assert band[0].months == months
    own = (ccnl_id, level) == ("scuole-materne-fism", "VI")
    assert (TerminationCause.DEATH in band[0].causes) is own


@pytest.mark.parametrize(
    ("working_days", "week", "assumed"),
    [(True, None, True), (True, 5, False), (False, None, False)],
)
def test_the_week_of_a_notice_in_working_days(
    working_days: bool, week: int | None, assumed: bool
) -> None:
    """The six-day week is assumed only when it counts and is not stated."""
    band = NoticeBand(levels=("D",), causes=(_D,), days=10, working_days=working_days)
    issues = week_issues(band, replace(_terms(), week_days=week))

    assert [i.code for i in issues] == ["notice_week_days_assumed"] * assumed
