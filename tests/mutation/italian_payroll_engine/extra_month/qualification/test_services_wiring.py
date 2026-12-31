"""Extra-month ratei counted with the CCNL accrual rule, or the default.

Hired on 16 June 2026, June has 15 employed days (16 to 30).  Under the
engine default (at least 15 days) June counts and the tredicesima accrues
7 months (June to December); under "more than 15 days" June does not count
and it accrues 6.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.assurance.rule_source.services import MISSING_SOURCE_CODE
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.compensation.models import (
    AccrualComparison,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.decision.services import REASON_CODE
from italian_payroll_engine.extra_month.qualification.services import (
    MISSING_ACCRUAL_PROVENANCE,
    month_accrual_rule,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_schedule
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.withholding.builders import (
    calendar_schedule,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.results import PeriodResult

_YEAR = 2026
_SLUG = "commercio-confcommercio"
_HIRED = EmploymentPeriod(date(_YEAR, 6, 16))
_SOURCE = RuleProvenance(
    status=ProvenanceStatus.DERIVED,
    location=SourceLocation(
        source_document=SourceDocument(
            document_id="ccnl-test", title="CCNL test", kind=SourceKind.ASSOCIAZIONE
        ),
        section="Art. 1, Tredicesima mensilità",
    ),
)
_MORE_THAN = ExtraMonthAccrualRule(
    min_days=15, comparison=AccrualComparison.MORE_THAN, provenance=_SOURCE
)


def _with_rule(rule: ExtraMonthAccrualRule | None) -> CCNL:
    ccnl = load_ccnl(_SLUG)
    params = ccnl.parameters.model_copy(update={"accrual_rule": rule})
    return ccnl.model_copy(update={"parameters": params})


class _Repo(BundledKnowledgeRepository):
    """Bundled data with the accrual rule of the CCNL replaced."""

    def __init__(self, rule: ExtraMonthAccrualRule | None) -> None:
        self._ccnl = _with_rule(rule)

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the CCNL with the replaced rule.

        Returns:
            The CCNL of the test.
        """
        assert ccnl_id == _SLUG
        return self._ccnl


def _tredicesima(
    rule: ExtraMonthAccrualRule | None, employment: EmploymentPeriod | None
) -> PeriodResult:
    calendar = WorkCalendar.from_additional_months(_YEAR, 14)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=_YEAR, month=12),
        payment_date=date(_YEAR, 12, 18),
        ccnl_id=_SLUG,
        level_code="4",
        run=PayrollRun.thirteenth(_YEAR, 12),
        employment_period=employment,
        withholding_schedule=calendar_schedule(calendar),
    )
    return calculate_period(request, repo=_Repo(rule), resolver=bundled_policies())


def _ratei(result: PeriodResult) -> dict[str, object]:
    (decision,) = (d for d in result.decisions if d.reason_code == REASON_CODE)
    return dict(decision.inputs)


def test_ccnl_without_the_clause_uses_the_default_as_missing() -> None:
    """No clause: at least 15 days, rule id of the CCNL, provenance missing."""
    rule = month_accrual_rule(_with_rule(None))
    assert (rule.min_days, rule.comparison) == (15, AccrualComparison.AT_LEAST)
    assert rule.rule == "ccnl/commercio-confcommercio:parameters.accrual_rule"
    assert rule.provenance is MISSING_ACCRUAL_PROVENANCE


def test_ccnl_clause_sets_threshold_and_source() -> None:
    """A stored clause gives the threshold, comparison and its record."""
    rule = month_accrual_rule(_with_rule(_MORE_THAN))
    assert (rule.min_days, rule.comparison) == (15, AccrualComparison.MORE_THAN)
    assert rule.provenance is _SOURCE
    assert "Tredicesima" in rule.source


def test_default_counts_a_fifteen_day_month() -> None:
    """At least 15 days: June counts, 7 ratei, and the rule is unsourced."""
    result = _tredicesima(None, _HIRED)
    ratei = _ratei(result)
    assert (ratei["months"], ratei["partial_months"]) == ("7", "1")
    assert (ratei["comparison"], ratei["rule_origin"]) == ("at_least", "engine_default")
    codes = [i.code for i in result.issues]
    assert MISSING_SOURCE_CODE in codes
    assert result.assurance.calculation is CalculationStatus.INCOMPLETE
    assert result.is_payable is False


def test_more_than_fifteen_days_leaves_the_month_out() -> None:
    """More than 15 days: June does not count, 6 ratei, from the CCNL clause."""
    default = _tredicesima(None, _HIRED)
    result = _tredicesima(_MORE_THAN, _HIRED)
    ratei = _ratei(result)
    assert (ratei["months"], ratei["fraction"]) == ("6", Decimal(6) / 12)
    assert (ratei["comparison"], ratei["rule_origin"]) == ("more_than", "ccnl")
    assert MISSING_SOURCE_CODE not in [i.code for i in result.issues]
    assert result.period_gross < default.period_gross


def test_whole_months_do_not_read_the_threshold() -> None:
    """A full-year worker accrues 12 whole months: no unsourced rule is read."""
    result = _tredicesima(None, None)
    assert _ratei(result)["partial_months"] == "0"
    assert MISSING_SOURCE_CODE not in [i.code for i in result.issues]


def test_accrual_built_by_the_caller_is_reported_as_request() -> None:
    """An accrual passed on the request keeps the rule the caller built."""
    schedule = run_schedule(ExtraMonthKind.THIRTEENTH, 12, Decimal(1))
    accrual = ExtraMonthAccrual.of(schedule, _YEAR, _HIRED)
    calendar = WorkCalendar.from_additional_months(_YEAR, 14)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=_YEAR, month=12),
        payment_date=date(_YEAR, 12, 18),
        ccnl_id=_SLUG,
        level_code="4",
        run=PayrollRun.thirteenth(_YEAR, 12),
        extra_month_accrual=accrual,
        withholding_schedule=calendar_schedule(calendar),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    assert _ratei(result)["rule_origin"] == "request"
    assert MISSING_SOURCE_CODE not in [i.code for i in result.issues]
