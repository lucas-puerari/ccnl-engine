"""Public end-of-service defaults, overrides and split bases."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    PublicEndOfService,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_TFS = PublicEndOfService.TFS
_INPS = PublicEndOfService.TFR_INPS
_DIRECT = PublicEndOfService.TFR_EMPLOYER
_NEW = date(2001, 1, 1)
_OLD = date(2000, 9, 1)


def _input(
    hire: date | None,
    stated: PublicEndOfService | None,
    *,
    fixed: bool = False,
    enrol: bool = False,
    agreement: str = "istruzione-ricerca-aran",
    level: str = "ASSISTENTE",
) -> PeriodInput:
    """Build a March request.

    Returns:
        A March input with known service when the hire date is stated.
    """
    return PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 31),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment=Employment(
            ccnl_id=agreement,
            level_code=level,
            employment_period=None if hire is None else EmploymentPeriod(hire),
            seniority=None
            if hire is None
            else SeniorityFact.since(hire, SenioritySource.EMPLOYER_RECORDS),
            public_end_of_service=stated,
            pension_fund=(
                PensionFundEnrolment("ESPERO", Decimal("0.01"), tfr_to_fund=True)
                if enrol
                else NoPensionFund()
            ),
            contract_type=FixedTerm(renewals=1) if fixed else Permanent(),
        ),
    )


def _parts(result: PeriodResult) -> dict[str, Decimal]:
    """Index amounts by contribution component.

    Returns:
        Amounts keyed by component name.
    """
    return {c.name: c.amount for c in result.contribution_breakdown.components}


def test_school_cia_tfr_split() -> None:
    """CIA joins the full TFR accrual, not the former TFS base."""
    result = PayrollEngine.bundled().calculate_period(_input(date(2025, 9, 1), None))
    (reduction,) = (i for i in result.pay_items if i.kind == "public_tfr_reduction")
    assert reduction.amount == Decimal("-33.77")
    parts = _parts(result)
    assert parts["tfr_employer"] == Decimal("129.66")
    assert parts["tfr_only_employer"] == Decimal("6.76")
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    assert decision.inputs["base"] == Decimal("1786.13")
    assert decision.inputs["quota"] == Decimal("123.42")
    assert "public_end_of_service_assumed" in {i.code for i in result.issues}


@pytest.mark.parametrize("regime", [_TFS, _INPS, _DIRECT])
def test_research_ente_allowance_enters_common_base(regime: PublicEndOfService) -> None:
    """EUR 100 enters common pay; it adds EUR 80 to the INPS funding base."""
    hire = _OLD if regime is _TFS else _NEW
    inp = _input(hire, regime, agreement="enti-ricerca-aran", level="VI")
    allowance = IndividualElement(
        "ind_ente", Decimal(100), extra_months=False, tfr_relevant=False
    )
    employment = replace(inp.employment, individual_elements=(allowance,))
    result = PayrollEngine.bundled().calculate_period(
        replace(inp, employment=employment)
    )
    parts = _parts(result)
    assert "tfr_only_employer" not in parts
    if regime is _TFS:
        assert parts["tfs_employee"] == Decimal("45.40")
        assert parts["tfs_employer"] == Decimal("128.94")
    else:
        (decision,) = (d for d in result.decisions if d.capability == "tfr")
        assert decision.inputs["base"] == Decimal("2270.13")
        if regime is _INPS:
            assert decision.inputs["quota"] == Decimal("156.87")
            assert parts["tfr_employer"] == Decimal("174.35")
        else:
            assert decision.inputs["quota"] == Decimal("168.16")
            assert "tfr_employer" not in parts


def test_school_cia_stays_out_of_tfs() -> None:
    """CIA contributes neither a worker nor an employer amount under TFS."""
    result = PayrollEngine.bundled().calculate_period(_input(_OLD, None))
    parts = _parts(result)
    assert parts["tfs_employee"] == Decimal("42.04")
    assert parts["tfs_employer"] == Decimal("119.40")
    assert "tfr_only_employer" not in parts
    assert not any(i.kind == "public_tfr_reduction" for i in result.pay_items)
