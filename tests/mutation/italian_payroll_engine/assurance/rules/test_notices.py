"""A notice: an issue that sets the calculation status and blocks nothing."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.assurance.models import BlockerCode, Payability
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.assurance.rules import assess
from italian_payroll_engine.capability.results import CapabilityReport
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.decision.rules import with_open_facts
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus

_PAID = date(2026, 3, 27)
_NOTICE = CalculationIssue(
    code="work_province_unknown",
    message="the province of work is not stated",
    status=CalculationStatus.PROVISIONAL,
    fact="work_province",
    capability="territorial_supplement",
    blocks=False,
)
_BLOCKING = replace(_NOTICE, message="the province is not stated", blocks=True)


def _report() -> CapabilityReport:
    return CapabilityReport(
        catalog_year=2026,
        gaps=(),
        rule_sources={"irpef": ProvenanceStatus.DERIVED},
        caller_supplied={},
    )


def test_an_issue_blocks_by_default() -> None:
    """Every issue is a blocker unless it says otherwise."""
    assert _BLOCKING.blocks is True
    plain = CalculationIssue(
        code="x_unknown",
        message="m",
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.RULE,
    )
    assert plain.blocks is True


@pytest.mark.parametrize(
    "status", [CalculationStatus.FINAL, CalculationStatus.PROVISIONAL]
)
def test_a_notice_is_final_or_provisional(status: CalculationStatus) -> None:
    """A notice never lowers the status below provisional."""
    assert replace(_NOTICE, status=status).status is status


@pytest.mark.parametrize(
    "status", [CalculationStatus.INCOMPLETE, CalculationStatus.REJECTED]
)
def test_an_incomplete_or_rejected_notice_is_refused(
    status: CalculationStatus,
) -> None:
    """An amount that cannot be determined always blocks."""
    with pytest.raises(ValueError, match="notice 'work_province_unknown' must be"):
        replace(_NOTICE, status=status)


def test_a_notice_adds_no_blocker() -> None:
    """Provisional status, no blocker, payable."""
    assurance = assess((_NOTICE,), (), _report(), (), EngineMode.SIMULATION, _PAID)
    assert assurance.calculation is CalculationStatus.PROVISIONAL
    assert assurance.blockers == ()
    assert assurance.payability is Payability.PAYABLE


def test_the_same_issue_blocking_is_a_missing_fact() -> None:
    """The blocking twin of the notice is a missing_fact blocker."""
    assurance = assess((_BLOCKING,), (), _report(), (), EngineMode.SIMULATION, _PAID)
    assert [(b.code, b.feature, b.detail) for b in assurance.blockers] == [
        (BlockerCode.MISSING_FACT, "territorial_supplement", "work_province")
    ]
    assert assurance.payability is Payability.NOT_PAYABLE


def test_a_notice_leaves_the_decisions_final() -> None:
    """Only a blocking missing fact makes the decisions provisional."""
    decision = CalculationDecision(
        capability="territorial_supplement",
        status=CalculationStatus.FINAL,
        reason_code="elements_applied",
        rule="second_level",
        rule_version="2026",
    )
    (kept,) = with_open_facts((decision,), (_NOTICE,))
    assert kept.status is CalculationStatus.FINAL
    (opened,) = with_open_facts((decision,), (_BLOCKING,))
    assert opened.status is CalculationStatus.PROVISIONAL


def test_the_period_result_lists_its_notices() -> None:
    """``notices`` keeps the issues that do not block, in order."""
    result = cast("PeriodResult", SimpleNamespace(issues=(_BLOCKING, _NOTICE)))
    assert PeriodResult.notices.fget(result) == (_NOTICE,)  # type: ignore[attr-defined]
