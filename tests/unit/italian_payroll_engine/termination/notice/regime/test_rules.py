"""The sub-sector is asked only when it could change the notice of the end.

The craft section of Logistica (Art. 6 F, p. 110) adds the notice of a
fixed-term worker who resigns and keeps every other notice; Servizi
ambientali art. 69 has two whole tables.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.services import _unstated
from italian_payroll_engine.termination.notice.fixed_term.models import (
    FixedTermEnd,
    FixedTermResignation,
)
from italian_payroll_engine.termination.notice.models import NoticeRules
from italian_payroll_engine.termination.notice.regime.rules import (
    _open_ended,
    regime_unknown,
)
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.working_time.subsector.models import SubsectorRules

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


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
    assert [(i.code, i.blocks) for i in effect.issues] == [(code, True)]
    assert not effect.decisions


def test_a_notice_of_a_sub_sector_alone_depends_on_the_regime() -> None:
    """With no general notice, any notice of a sub-sector is another one."""
    ccnl = load_ccnl("alimentari-federalimentare")
    assert ccnl.work_rules is not None
    work = ccnl.work_rules.model_copy(update={"notice": None})
    request = SimpleNamespace(
        employer=SimpleNamespace(subsector=None, options={}),
        contract_type=Permanent(),
        employment_period=None,
        level_code="3",
        category=None,
    )

    assert regime_unknown(
        ccnl.model_copy(update={"work_rules": work}),
        cast("PeriodCalculationRequest", request),
    )


_TOURISM = "industria-turistica-federturismo"
_SUBSECTOR = "pubblici_esercizi"
_SOURCE = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_BAND = NoticeBand(levels=("C1",), causes=(_D, _R), days=30)
_NOTICE = NoticeRules(bands=(_BAND,), provenance=_SOURCE)
_SEASONAL_BAND = _BAND.model_copy(update={"days": 15})
_RESIGNATION = FixedTermResignation(provenance=_SOURCE)
_HIRED = date(2026, 3, 1)
_ENDED = date(2026, 3, 10)


def _request(
    *,
    category: WorkerCategory | None = None,
    seasonal: bool = False,
    subsector: str | None = None,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=_TOURISM,
        level_code="C1",
        employer=EmployerProfile(
            headcount=Headcount(10),
            options={"seasonal_business": "seasonal"} if seasonal else {},
            subsector=subsector,
        ),
        category=category,
        employment_period=EmploymentPeriod(_HIRED, _ENDED, ended_by=_D),
    )


def _agreement(general: NoticeRules, own: NoticeRules) -> CCNL:
    ccnl = load_ccnl(_TOURISM)
    work = ccnl.work_rules
    assert work is not None
    return ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "notice": general,
                    "subsector_rules": {_SUBSECTOR: SubsectorRules(notice=own)},
                }
            ),
        }
    )


@pytest.mark.parametrize(
    ("band_level", "band_categories", "worker_category", "asked"),
    [
        pytest.param("C2", (), WorkerCategory.IMPIEGATO, False, id="other-level"),
        pytest.param(
            "C1",
            (WorkerCategory.OPERAIO,),
            WorkerCategory.IMPIEGATO,
            False,
            id="other-category",
        ),
        pytest.param(
            "C1",
            (WorkerCategory.IMPIEGATO,),
            WorkerCategory.IMPIEGATO,
            True,
            id="matching-category",
        ),
        pytest.param(
            "C1", (WorkerCategory.OPERAIO,), None, True, id="unknown-category"
        ),
        pytest.param("C1", (), WorkerCategory.IMPIEGATO, True, id="all-categories"),
    ],
)
def test_only_a_change_to_the_workers_band_requires_the_subsector(
    band_level: str,
    band_categories: tuple[WorkerCategory, ...],
    worker_category: WorkerCategory | None,
    *,
    asked: bool,
) -> None:
    """The sub-sector adds ten days only for the level and categories of the band."""
    band = NoticeBand(
        levels=(band_level,), categories=band_categories, causes=(_D,), days=30
    )
    general = NoticeRules(bands=(band,), provenance=_SOURCE)
    own = NoticeRules(bands=(band.model_copy(update={"days": 40}),), provenance=_SOURCE)

    assert (
        regime_unknown(_agreement(general, own), _request(category=worker_category))
        is asked
    )


@pytest.mark.parametrize(
    "change",
    [
        pytest.param(
            {"conventional_seniority_max_months": 36}, id="conventional-seniority"
        ),
        pytest.param(
            {"fixed_term_resignation": _RESIGNATION}, id="fixed-term-resignation"
        ),
        pytest.param(
            {"fixed_term_end": FixedTermEnd(provenance=_SOURCE)}, id="fixed-term-end"
        ),
        pytest.param(
            {"provenance": RuleProvenance(status=ProvenanceStatus.MISSING)}, id="source"
        ),
    ],
)
def test_permanent_notice_ignores_differences_in_unused_clauses(
    change: dict[str, object],
) -> None:
    """None of these differences can affect the worker's open-ended notice."""
    own = _NOTICE.model_copy(update=change)

    assert not regime_unknown(_agreement(_NOTICE, own), _request())


@pytest.mark.parametrize(
    ("seasonal", "same_schedule", "asked"),
    [
        pytest.param(False, False, False, id="ordinary-employer"),
        pytest.param(True, False, True, id="seasonal-employer-different-notice"),
        pytest.param(True, True, False, id="seasonal-employer-same-notice"),
    ],
)
def test_seasonal_notice_requires_the_subsector_only_if_it_applies_and_differs(
    *, seasonal: bool, same_schedule: bool, asked: bool
) -> None:
    """The general fifteen-day seasonal band matters only to seasonal employers."""
    general = _NOTICE.model_copy(update={"seasonal_bands": (_SEASONAL_BAND,)})
    own = general if same_schedule else _NOTICE

    assert (
        regime_unknown(_agreement(general, own), _request(seasonal=seasonal)) is asked
    )


def test_ordinary_notice_has_no_seasonal_bands() -> None:
    """The reduced rules have an empty table, the notice model's no-band value."""
    general = _NOTICE.model_copy(update={"seasonal_bands": (_SEASONAL_BAND,)})

    reduced = _open_ended(general, _request(), seasonal=False)

    assert reduced is not None
    assert reduced.seasonal_bands == ()


def test_a_stated_subsector_is_not_asked() -> None:
    """Even a different notice does not need clarification when the firm says so."""
    longer = _BAND.model_copy(update={"days": 40})
    own = NoticeRules(bands=(longer,), provenance=_SOURCE)

    assert not regime_unknown(_agreement(_NOTICE, own), _request(subsector=_SUBSECTOR))


@pytest.mark.parametrize(
    ("period", "own_clause", "general_clause", "asked"),
    [
        pytest.param(None, _RESIGNATION, None, False, id="no-period"),
        pytest.param(
            EmploymentPeriod(_HIRED, _ENDED, ended_by=_D),
            _RESIGNATION,
            None,
            False,
            id="dismissal",
        ),
        pytest.param(
            EmploymentPeriod(_HIRED, _ENDED, ended_by=_R),
            None,
            None,
            False,
            id="no-resignation-clause",
        ),
        pytest.param(
            EmploymentPeriod(_HIRED, _ENDED, ended_by=_R),
            _RESIGNATION,
            _RESIGNATION,
            False,
            id="same-resignation-clause",
        ),
        pytest.param(
            EmploymentPeriod(_HIRED, _ENDED, ended_by=_R),
            _RESIGNATION,
            None,
            True,
            id="subsector-resignation-clause",
        ),
    ],
)
def test_fixed_term_notice_requires_a_distinct_subsector_resignation_rule(
    period: EmploymentPeriod | None,
    own_clause: FixedTermResignation | None,
    general_clause: FixedTermResignation | None,
    *,
    asked: bool,
) -> None:
    """A different ordinary band alone does not provide fixed-term notice."""
    general = _NOTICE.model_copy(update={"fixed_term_resignation": general_clause})
    own = _NOTICE.model_copy(update={"fixed_term_resignation": own_clause})
    if own_clause is None:
        own = own.model_copy(update={"bands": (_BAND.model_copy(update={"days": 40}),)})
    request = replace(
        _request(),
        contract_type=FixedTerm(renewals=0, term_ends_on=date(2026, 12, 31)),
        employment_period=period,
    )

    assert regime_unknown(_agreement(general, own), request) is asked
