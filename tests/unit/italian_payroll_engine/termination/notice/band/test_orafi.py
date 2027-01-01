"""Orafi: Parte prima in working days, Parte seconda and terza in months.

Renewal of 10 February 2026, Parte prima art. 7: "Fino a 5 anni 15 giorni di
lavoro"; sickness and injury suspend the notice "nel caso di licenziamento".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.services import _unstated
from italian_payroll_engine.termination.notice.service.rules import service_band
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.termination.notice.types import NoticeAbsence

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_CCNL = "orafi-argentieri-industria-federorafi"


def _terms(
    level: str,
    category: WorkerCategory | None,
    roles: frozenset[str] | None = frozenset(),
) -> NoticeTerms:
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    return NoticeTerms(
        rules=rules.notice,
        level=level,
        seniority=SeniorityFact.since(
            date(2019, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        ended_on=date(2026, 3, 2),
        ended_by=_D,
        just_cause=False,
        permanent=True,
        monthly=Decimal(2000),
        yearly_payments=Decimal(13),
        rule="test",
        rule_version="test",
        category=category,
        roles=roles,
    )


@pytest.mark.census("orafi-argentieri-industria-federorafi")
@pytest.mark.parametrize(
    ("level", "category", "roles", "expected"),
    [
        ("5", WorkerCategory.OPERAIO, frozenset(), (0, 20, True)),
        ("5", WorkerCategory.OPERAIO, frozenset({"parte_seconda"}), (2, 0, False)),
        ("5S", WorkerCategory.IMPIEGATO, frozenset(), (2, 0, False)),
        ("3", WorkerCategory.IMPIEGATO, frozenset(), (1, 15, False)),
        ("6", None, frozenset(), (3, 0, False)),
        ("7Q", WorkerCategory.QUADRO, frozenset(), (3, 0, False)),
    ],
)
def test_the_band_by_part_and_category(
    level: str,
    category: WorkerCategory | None,
    roles: frozenset[str],
    expected: tuple[int, int, bool],
) -> None:
    """Seven years: an operaio 20 working days, Parte seconda and terza months."""
    band, _ = service_band(_terms(level, category, roles), _D, date(2026, 3, 2))

    assert band is not None
    assert (band.months, band.days, band.working_days) == expected


def test_the_roles_are_asked_at_5() -> None:
    """Level 5 holds Parte seconda: unknown roles leave the notice out."""
    effect = _unstated(_terms("5", WorkerCategory.OPERAIO, None), _D)

    assert effect is not None
    assert [i.code for i in effect.issues] == ["notice_roles_unknown"]


def test_absences_suspend_a_dismissal_only() -> None:
    """Sickness and injury, on a dismissal."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.suspended_on == (_D,)
    assert set(work.notice.suspended_by) == {
        NoticeAbsence.SICKNESS,
        NoticeAbsence.INJURY,
    }
