"""The sub-sector is asked only when it could change the notice of the end.

The craft section of Logistica (Art. 6 F, p. 110) adds the notice of a
fixed-term worker who resigns and keeps every other notice; Servizi
ambientali art. 69 has two whole tables.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.inputs import (
    TerminationCause,
)
from italian_payroll_engine.termination.notice.band.services import _unstated
from italian_payroll_engine.termination.notice.regime.rules import regime_unknown
from italian_payroll_engine.termination.notice.services import NoticeTerms

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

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
