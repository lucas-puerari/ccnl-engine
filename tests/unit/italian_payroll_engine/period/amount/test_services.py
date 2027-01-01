"""Amounts and notices returned by the monetary stage alone."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    ContributableHours,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.amount.services import _compute_amounts
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import (
    amounts_input,
    variable_events,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput


def _input(run: PayrollRun) -> _AmountsInput:
    """Resolve the amounts input for a live-in domestic worker in December.

    Returns:
        The input with no variable events.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 24),
        run=run,
        employer=EmployerProfile(headcount=Headcount(1)),
        ccnl_id="lavoro-domestico-convivente",
        level_code="A",
        weekly_hours=WeeklyHours(Decimal(40)),
        contributable_hours=ContributableHours(Decimal(100)),
        opening_state=PeriodState.zero(),
    )
    return _amounts_input(request)


def _amounts_input(request: PeriodCalculationRequest) -> _AmountsInput:
    ctx = build_context(request, bundled_repository(), bundled_policies())
    return amounts_input(
        ctx, variable_events(ctx)[0], None, None, ivs_ceiling_applies=False
    )


@pytest.mark.parametrize(
    ("run", "paid_hours"),
    [(PayrollRun.regular(2026, 12), 100), (PayrollRun.thirteenth(2026, 12), 0)],
)
def test_household_assistance_and_tax(run: PayrollRun, paid_hours: int) -> None:
    """Domestic CCNL art. 54 charges 2 and 4 cents per paid hour, none on the 13th."""
    inp = _input(run)
    amounts, contributions, tax, recovery = _compute_amounts(inp)
    assistance = amounts.assistance
    assert assistance is not None
    assert assistance.hours == Decimal(paid_hours)
    assert assistance.employee == Decimal("0.02") * paid_hours
    assert assistance.employer == Decimal("0.04") * paid_hours
    # The household is not a withholding agent, but still accounts for INPS.
    # INPS domestic 2026: over 24 weekly hours, worker share EUR 0.31/hour.
    assert (
        contributions.employee == amounts.inps_employee == Decimal("0.31") * paid_hours
    )
    assert (
        amounts.period_irpef
        == amounts.period_surtax
        == amounts.period_tratt
        == Decimal(0)
    )
    assert tax.ordinary_tax == 0
    assert recovery is None


@pytest.mark.parametrize(
    ("contract", "level", "headcount", "code", "fact", "blocks"),
    [
        (
            "metalmeccanico-artigianato",
            "3",
            14,
            "cigs_indotto_unknown",
            "cigs_indotto",
            None,
        ),
        (
            "metalmeccanico-artigianato",
            "3",
            15,
            "cigs_indotto_unknown",
            "cigs_indotto",
            None,
        ),
        (
            "metalmeccanico-artigianato",
            "3",
            16,
            "cigs_indotto_unknown",
            "cigs_indotto",
            True,
        ),
        (
            "commercio-confcommercio",
            "4",
            4,
            "fis_reduction_unknown",
            "fis_reduction",
            True,
        ),
        (
            "commercio-confcommercio",
            "4",
            5,
            "fis_reduction_unknown",
            "fis_reduction",
            True,
        ),
        (
            "commercio-confcommercio",
            "4",
            6,
            "fis_reduction_unknown",
            "fis_reduction",
            None,
        ),
        (
            "consorzi-di-bonifica-snebi",
            "D100",
            50,
            "cuaf_exemption_unknown",
            "cuaf_exemption",
            True,
        ),
        (
            "operai-agricoli-florovivaisti",
            "Area1",
            10,
            "agricultural_zone_unknown",
            "agricultural_zone",
            True,
        ),
    ],
)
def test_applicable_inps_facts_are_blockers(
    contract: str, level: str, headcount: int, code: str, fact: str, blocks: bool | None
) -> None:
    """Surface the applicable INPS omissions, not the irrelevant ones.

    D.Lgs. 148/2015: craft indotto CIGS above 15 (art. 20), FIS reduction
    through 5 (art. 29). INPS circulars 104/2023 §2.c and 43/2026 §7 cover
    respectively reclamation consortia and agricultural work zones.
    """
    inp = _amounts_input(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=contract,
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(headcount=Headcount(headcount)),
            opening_state=PeriodState.zero(),
        )
    )
    amounts, _, _, _ = _compute_amounts(inp)
    expected = [] if blocks is None else [(fact, blocks)]
    assert [
        (issue.fact, issue.blocks) for issue in amounts.issues if issue.code == code
    ] == expected


@pytest.mark.parametrize(
    ("start_year", "minor_child", "blocks"),
    [(2021, None, False), (2022, None, True), (2023, None, True), (2026, False, False)],
)
def test_impatriati_needs_child_status_only_in_the_five_year_window(
    start_year: int, minor_child: bool | None, blocks: bool
) -> None:
    """D.Lgs. 209/2023 art. 5: only an active regime needs the missing fact."""
    inp = _amounts_input(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            impatriati=ImpatriatiRegime(date(start_year, 1, 1), minor_child),
        )
    )
    amounts, _, _, _ = _compute_amounts(inp)
    assert [
        issue.blocks
        for issue in amounts.issues
        if issue.code == "impatriati_minor_child_unknown"
    ] == ([True] if blocks else [])


@pytest.mark.parametrize(
    ("young", "rate"), [(None, "0.02"), (False, "0.02"), (True, "0.022")]
)
def test_cometa_carries_the_open_young_member_issue(
    young: bool | None, rate: str
) -> None:
    """Cometa uses the C3 minimum; absent young status defaults to 2% and blocks."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
        opening_state=PeriodState.zero(),
        pension_fund=PensionFundEnrolment(
            "COMETA", Decimal("0.012"), tfr_to_fund=True, young_member=young
        ),
    )
    amounts, _, _, _ = _compute_amounts(_amounts_input(request))
    assert amounts.pension is not None
    # C3 table effective 1 June 2025, times the employer rate in the Cometa clause.
    assert amounts.pension.employer == (Decimal("2158.26") * Decimal(rate)).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )
    found = [
        i.blocks
        for i in amounts.issues
        if i.code == "pension_fund_young_member_unknown"
    ]
    assert found == ([True] if young is None else [])
