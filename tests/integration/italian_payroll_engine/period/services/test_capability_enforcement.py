"""Capability report of a run against the 2026 registry.

An ordinary month covers every capability that applies to it; the
unsupported ones are not applicable or outside the input. A closing run
settles rubber residual leave, but still needs TFR revaluation; a sickness
episode executes a native capability.
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from datetime import date

import pytest

from italian_payroll_engine.assurance.models import BlockerCode, CoverageStatus
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.capability.results import (
    CapabilityGapKind,
    CapabilityReport,
    CapabilityScope,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.family.inputs import FamilyComposition
from italian_payroll_engine.inputs import NoPensionFund
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.integration.italian_payroll_engine.sickness.builders import (
    march_sickness_episode,
)
from tests.integration.italian_payroll_engine.surtax.residence.builders import (
    COMUNE_BELFIORE,
    REGIONE,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_CCNL = "chimica-farmaceutica-federchimica"
#: A CCNL whose Art. 16 leave is settled at termination.
_NO_BASIS = "gomma-plastica-federazione-gomma-plastica"
_LEVEL = "E2"
_YEAR = 2026
_RESIDUAL_LEAVE = "termination_residual_leave"
_TFR_REVALUATION = "tfr_revaluation"


def _req(month: int = 1) -> PeriodCalculationRequest:
    """Return the run of ``month``, resident in Alghero.

    Without a residence the surtaxes are unresolved gaps of every run, and
    without a fact that rules it out the renewal regime on the minimo is a
    partial one
    (:mod:`tests.integration.italian_payroll_engine.irpef.declaration.builders`).

    Returns:
        The request of the regular run of ``month`` 2026.
    """
    return PeriodCalculationRequest(
        pension_fund=NoPensionFund(),
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=_YEAR, month=month),
        payment_date=date(_YEAR, month, 28),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        seniority=new_hire(),
        opening_state=PeriodState.zero(),
        regione=REGIONE,
        comune_belfiore=COMUNE_BELFIORE,
        prior_year=RENEWAL_WAIVED,
    )


def _gap_kinds(request: PeriodCalculationRequest) -> dict[str, CapabilityGapKind]:
    report = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    ).capability_report
    return {gap.feature: gap.kind for gap in report.gaps}


class TestOrdinaryMonth:
    """An ordinary month leaves no gap: nothing unsupported applies."""

    def test_report_is_complete(self) -> None:
        """With the residence and the family stated: complete, no blocker."""
        stated = replace(_req(), family_composition=FamilyComposition())
        result = calculate_period(
            stated, repo=bundled_repository(), resolver=bundled_policies()
        )
        assert isinstance(result.capability_report, CapabilityReport)
        assert result.capability_report.catalog_year == _YEAR
        assert result.capability_report.gaps == ()
        assert result.assurance.coverage is CoverageStatus.COMPLETE
        assert not any(
            b.code is BlockerCode.CAPABILITY_NOT_COMPUTED for b in result.blockers
        )

    @pytest.mark.parametrize(
        ("feature", "scope"),
        [
            ("base_salary", CapabilityScope.APPLICABLE),
            ("irpef", CapabilityScope.APPLICABLE),
            ("somma_esente", CapabilityScope.APPLICABLE),
            ("overtime", CapabilityScope.NOT_APPLICABLE),
            ("family_deductions", CapabilityScope.NOT_APPLICABLE),
            (_RESIDUAL_LEAVE, CapabilityScope.NOT_APPLICABLE),
            ("inail", CapabilityScope.NOT_APPLICABLE),
            ("contribution_exemption", CapabilityScope.NOT_APPLICABLE),
            ("maternity_leave", CapabilityScope.NOT_APPLICABLE),
        ],
    )
    def test_scope_of_each_capability(
        self, feature: str, scope: CapabilityScope
    ) -> None:
        """Core stages apply; events, unsupported and absent facts do not."""
        report = calculate_period(
            _req(), repo=bundled_repository(), resolver=bundled_policies()
        ).capability_report
        assert report.scope[feature] is scope


class TestClosingRun:
    """A closing run settles leave but still needs TFR revaluation."""

    def test_termination_run_is_incomplete(self) -> None:
        """Art. 16 (p. 41) pays accrued leave at exit: 20 days x 8 hours.

        At level I the annual quota is 20 x 8 x 1,614.73 / 173;
        only TFR fund revaluation (art. 2120 c. 5 c.c.) remains unresolved.
        """
        request = replace(
            _req(month=3),
            ccnl_id=_NO_BASIS,
            level_code="G",
            run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
        )
        result = calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        )
        assert _gap_kinds(request) == {
            _TFR_REVALUATION: CapabilityGapKind.UNRESOLVED,
        }
        assert (
            result.capability_report.scope[_RESIDUAL_LEAVE]
            is CapabilityScope.APPLICABLE
        )
        assert result.assurance.coverage is CoverageStatus.INCOMPLETE
        assert (BlockerCode.CALCULATION_ISSUE, _RESIDUAL_LEAVE) not in {
            (b.code, b.feature) for b in result.blockers
        }
        assert not result.is_payable

    def test_employment_ending_in_month_closes_it(self) -> None:
        """A regular run of the month the employment ends in is the last."""
        period = EmploymentPeriod(
            started_on=date(2020, 1, 1), ended_on=date(2026, 3, 15)
        )
        request = replace(
            _req(month=3),
            ccnl_id=_NO_BASIS,
            level_code="G",
            employment_period=period,
        )
        assert _gap_kinds(request) == {
            _TFR_REVALUATION: CapabilityGapKind.UNRESOLVED,
        }

    def test_extra_month_run_does_not_close_it(self) -> None:
        """The tredicesima paid in the last month leaves the closing to the payslip."""
        period = EmploymentPeriod(
            started_on=date(2020, 1, 1), ended_on=date(2026, 3, 15)
        )
        run = PayrollRun(run_kind=RunKind.THIRTEENTH, month=3, year=2026)
        request = replace(
            _req(month=3),
            employment_period=period,
            run=run,
            extra_month_settlements=(),
        )
        assert _RESIDUAL_LEAVE not in _gap_kinds(request)

    def test_employment_ending_later_does_not(self) -> None:
        """An end date in a later month leaves the run ordinary."""
        period = EmploymentPeriod(
            started_on=date(2020, 1, 1), ended_on=date(2026, 4, 1)
        )
        assert _gap_kinds(replace(_req(month=3), employment_period=period)) == {}


class TestNativeSickness:
    """A sickness episode executes a native capability."""

    def test_sickness_episode_leaves_no_gap(self) -> None:
        """For an operaio INPS cover is known: sickness opens no gap."""
        request = replace(
            _req(month=3),
            events=(march_sickness_episode(),),
            category=WorkerCategory.OPERAIO,
        )
        result = calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        )
        assert _gap_kinds(request) == {}
        assert result.capability_report.scope["sickness"] is CapabilityScope.APPLICABLE

    def test_unknown_cover_leaves_a_partial_result(self) -> None:
        """Without the category INPS cover is unknown: the result is partial."""
        request = replace(_req(month=3), events=(march_sickness_episode(),))
        result = calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        )
        assert _gap_kinds(request) == {"sickness": CapabilityGapKind.PARTIAL_RESULT}
        assert not result.is_payable


class TestReportValue:
    """The report is frozen and deterministic."""

    def test_report_is_frozen(self) -> None:
        """Assigning to capability_report raises FrozenInstanceError."""
        result = calculate_period(
            _req(), repo=bundled_repository(), resolver=bundled_policies()
        )
        with pytest.raises(FrozenInstanceError):
            result.capability_report = CapabilityReport.empty(_YEAR)  # type: ignore[misc]

    def test_same_request_same_report(self) -> None:
        """capability_report is deterministic for identical requests."""
        req = _req(month=3)
        assert calculate_period(
            req, repo=bundled_repository(), resolver=bundled_policies()
        ).capability_report == (
            calculate_period(
                req, repo=bundled_repository(), resolver=bundled_policies()
            ).capability_report
        )
