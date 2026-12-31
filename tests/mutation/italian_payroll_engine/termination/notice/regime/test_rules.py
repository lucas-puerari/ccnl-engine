"""The sub-sector is asked only when it could change the notice of the end.

The craft section of Logistica (Art. 6 F, p. 110) adds the notice of a
fixed-term worker who resigns and keeps every other notice; Servizi
ambientali art. 69 has two whole tables.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    FixedTerm,
    Permanent,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.termination.notice.band.services import _unstated
from italian_payroll_engine.termination.notice.services import NoticeTerms
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

_TERM = FixedTerm(renewals=0, term_ends_on=date(2026, 12, 31))
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_LOGISTICA = ("logistica-trasporto-confetra", "3")


def _asked(
    contract: Permanent | FixedTerm,
    cause: TerminationCause,
    subsector: str | None = None,
    ccnl: tuple[str, str] = _LOGISTICA,
) -> bool:
    """Return whether the run of the end asks for the sub-sector.

    Returns:
        ``True`` when it reports ``notice_regime_unknown``.
    """
    worker = Leaver(
        *ccnl,
        date(2025, 9, 1),
        WorkerCategory.OPERAIO,
        contract,
        subsector=subsector,
    )
    result = terminate(worker, date(2026, 3, 10), cause)
    return "notice_regime_unknown" in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("contract", "cause", "asked"),
    [
        (Permanent(), _D, False),
        (Permanent(), _R, False),
        (_TERM, _R, True),
    ],
    ids=["dismissed", "resigned", "term-resigned"],
)
def test_the_craft_clause_asks_only_a_fixed_term_resignation(
    contract: Permanent | FixedTerm, cause: TerminationCause, asked: bool
) -> None:
    """The bands of the craft rule are those of art. 36 but for that clause."""
    assert _asked(contract, cause) is asked


@pytest.mark.parametrize(
    ("cause", "ccnl"),
    [(_D, _LOGISTICA), (_R, ("igiene-ambientale-utilitalia", "C1"))],
    ids=["dismissed", "no-clause"],
)
def test_a_fixed_term_without_a_notice_is_refused(
    cause: TerminationCause, ccnl: tuple[str, str]
) -> None:
    """No sub-sector could give it a notice: the run does not ask for one."""
    with pytest.raises(InvalidInputError, match="open-ended"):
        _asked(_TERM, cause, None, ccnl)


def test_a_stated_sub_sector_is_not_asked() -> None:
    """The craft firm says so."""
    assert not _asked(_TERM, _R, "artigianato")


def test_two_tables_ask_at_every_end() -> None:
    """Servizi ambientali, a permanent worker dismissed."""
    assert _asked(Permanent(), _D, None, ("igiene-ambientale-utilitalia", "C1"))


@pytest.mark.parametrize(
    ("options", "subsector", "asked"),
    [
        ({}, None, False),
        ({"seasonal_business": "ordinary"}, None, False),
        ({"seasonal_business": "seasonal"}, None, True),
        ({"seasonal_business": "seasonal"}, "pubblici_esercizi", False),
    ],
    ids=["not-stated", "all-year", "seasonal", "seasonal-stated"],
)
def test_the_notice_of_a_seasonal_hotel_asks_only_a_seasonal_firm(
    options: dict[str, str], subsector: str | None, asked: bool
) -> None:
    """Industria turistica: the fifteen days are of the hotels and campsites."""
    worker = Leaver(
        "industria-turistica-federturismo",
        "C1",
        date(2025, 9, 1),
        WorkerCategory.IMPIEGATO,
        subsector=subsector,
        options=options,
    )
    result = terminate(worker, date(2026, 3, 10))
    codes = {i.code for i in result.issues}
    assert ("notice_regime_unknown" in codes) is asked


@pytest.mark.parametrize(
    ("category", "asked"),
    [
        (WorkerCategory.OPERAIO, False),
        (WorkerCategory.IMPIEGATO, True),
        (None, True),
    ],
)
def test_only_the_worker_whose_notice_changes_is_asked(
    category: WorkerCategory | None, *, asked: bool
) -> None:
    """Area comunicazione: the ICT firms change the notice of the impiegati."""
    worker = Leaver(
        "comunicazione-artigianato-confartigianato", "4", date(2025, 9, 1), category
    )
    result = terminate(worker, date(2026, 3, 10))
    assert ("notice_regime_unknown" in {i.code for i in result.issues}) is asked


def test_a_ccnl_without_sub_sector_rules_asks_nothing() -> None:
    """Terme has one notice."""
    assert not _asked(Permanent(), _D, None, ("aziende-termali-federterme", "6"))


@pytest.mark.parametrize(
    ("unknown", "code"),
    [(True, "notice_regime_unknown"), (False, "notice_rule_missing")],
)
def test_only_subsectors_supply_notice(unknown: bool, code: str) -> None:
    """Without a general rule, name the employer fact rather than assume a table."""
    terms = NoticeTerms(
        rules=None,
        level="1",
        seniority=None,
        ended_on=date(2026, 3, 10),
        ended_by=_D,
        just_cause=False,
        permanent=True,
        monthly=Decimal(1000),
        yearly_payments=Decimal(13),
        rule="notice",
        rule_version="1",
        regime_unknown=unknown,
    )
    effect = _unstated(terms, _D)
    assert effect is not None
    assert [issue.code for issue in effect.issues] == [code]
    assert not effect.decisions
