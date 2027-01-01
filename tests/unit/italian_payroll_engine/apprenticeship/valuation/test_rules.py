"""Notices for an unstated apprenticeship valuation."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.apprenticeship.valuation.rules import valuation_issue
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import Apprentice
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.apprenticeship.models import ApprenticeshipTrack
    from italian_payroll_engine.period.context.services import RunContext


def _context(months: int) -> RunContext:
    years, month = divmod(months, 12)
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026 + years, month=month + 1),
            payment_date=date(2026 + years, month + 1, 28),
            ccnl_id="lavanderie-industriali-assosistema",
            level_code="A2",
            employer=EmployerProfile(headcount=Headcount(10)),
            contract_type=Apprentice(months),
            category=WorkerCategory.OPERAIO,
            roles=frozenset({"team_lead"}),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ),
        bundled_repository(),
        bundled_policies(),
    )


def _a2_track(ccnl: CCNL) -> ApprenticeshipUnderClassification:
    return next(
        track
        for track in ccnl.apprenticeship
        if isinstance(track, ApprenticeshipUnderClassification)
        and "A2" in track.destination_levels
    )


def _amount(value: str) -> TimeSeries:
    return TimeSeries.model_validate({
        "periods": [{"valid_from": "2026-01-01", "valid_until": None, "value": value}]
    })


@pytest.mark.parametrize("sourced", [True, False])
def test_unknown_valuation_noticed_when_it_changes_the_period(*, sourced: bool) -> None:
    """At month 12, compare the selected track's pay without increments.

    A2 passes at 12 instead of 20 months when found fit.
    """
    ctx = _context(12)
    ccnl = ctx.contract.ccnl
    track = _a2_track(ccnl)
    provenance = track.provenance if sourced else None
    manual = track.model_copy(
        update={
            "categories": (WorkerCategory.OPERAIO,),
            "provenance": provenance,
        }
    )
    clerical = track.model_copy(
        update={
            "name": "clerical",
            "categories": (WorkerCategory.IMPIEGATO,),
            "valuation_months": None,
        }
    )
    supplement = Allowance(
        code="TEAM_LEAD",
        description="Team lead supplement",
        monthly=_amount("0"),
        role="team_lead",
        percentage_rate=Decimal("0.10"),
        percentage_include_seniority=True,
    )
    a1 = ccnl.level_by_code("A1").model_copy(
        update={
            "base_salary": _amount("1000.00"),
            "fixed_allowances": (),
        }
    )
    a2 = ctx.contract.level.model_copy(
        update={
            "base_salary": _amount("1200.00"),
            "fixed_allowances": (supplement,),
        }
    )
    increments = ccnl.parameters.seniority_increments.model_copy(
        update={
            "apprentice_amount": _amount("20.00"),
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "apprenticeship": (manual, clerical),
            "levels": tuple(
                {"A1": a1, "A2": a2}.get(level.code, level) for level in ccnl.levels
            ),
            "parameters": ccnl.parameters.model_copy(
                update={"seniority_increments": increments}
            ),
        }
    )
    issue = valuation_issue(
        replace(ctx, contract=replace(ctx.contract, ccnl=ccnl, level=a2))
    )

    assert issue is not None
    assert issue.code == "apprentice_valuation_unknown"
    assert issue.fact == "valuation_passed"
    assert issue.blocks is False
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.PROVISIONAL
    if sourced:
        assert provenance is not None
        assert provenance.location is not None
        assert issue.source == provenance.location
    else:
        assert issue.source is None
    # A1 pays only the base; A2 pays 1200 + 10% of 1200, not 10% of 1220.
    assert "level A1, 1000.00 a month" in issue.message
    assert "level A2 after 12 months, 1320.00 a month" in issue.message


@pytest.mark.parametrize("kind", ["category", "percentage"])
def test_a_track_without_valuation_is_silent(kind: str) -> None:
    """A category-specific track and a percentage track need no outcome."""
    ctx = _context(12)
    ccnl = ctx.contract.ccnl
    track = _a2_track(ccnl)
    tracks: tuple[ApprenticeshipTrack, ...]
    if kind == "category":
        manual = track.model_copy(
            update={
                "categories": (WorkerCategory.OPERAIO,),
                "valuation_months": None,
            }
        )
        clerical = track.model_copy(
            update={
                "name": "clerical",
                "categories": (WorkerCategory.IMPIEGATO,),
            }
        )
        tracks = (manual, clerical)
    else:
        percentage = ApprenticeshipPercentage.model_validate({
            "name": "percentage",
            "destination_levels": ["A2"],
            "periods": [{"months_from": 0, "months_until": None, "percentage": "0.9"}],
        })
        tracks = (percentage,)
    ccnl = ccnl.model_copy(update={"apprenticeship": tracks})

    assert (
        valuation_issue(replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))) is None
    )


@pytest.mark.parametrize("months", [11, 20])
def test_unknown_valuation_in_a_month_it_leaves_alone_is_silent(months: int) -> None:
    """Before month 12 and from month 20, both outcomes pay the same level."""
    assert valuation_issue(_context(months)) is None
