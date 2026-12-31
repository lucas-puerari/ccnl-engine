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
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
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
from italian_payroll_engine.severance.public.base.rules import tfr_only_pay
from italian_payroll_engine.severance.public.regime.rules import (
    _check_tfs,
    with_public_regime,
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


@pytest.mark.parametrize(
    ("hire", "stated", "fixed", "enrol", "expected"),
    [
        (_NEW, None, False, False, _INPS),
        (_OLD, None, False, False, _TFS),
        (_OLD, None, False, True, _INPS),
        (_OLD, _INPS, False, False, _INPS),
        (_NEW, _DIRECT, False, False, _DIRECT),
        (None, None, True, False, _INPS),
        (None, None, False, False, None),
    ],
)
def test_regime_resolution(
    hire: date | None,
    stated: PublicEndOfService | None,
    fixed: bool,
    enrol: bool,
    expected: PublicEndOfService | None,
) -> None:
    """Defaults follow the known facts but a valid explicit choice wins."""
    inp = _input(hire, stated, fixed=fixed, enrol=enrol)
    request, issue = with_public_regime(
        inp.calculation_request(), load_ccnl(inp.employment.ccnl_id).meta
    )
    assert request.public_end_of_service is expected
    if stated is None and expected is not None:
        assert issue is not None
        assert not issue.blocks
        assert f"Assumed {expected.value}" in issue.message
    else:
        assert issue is None


@pytest.mark.parametrize("stated", [None, _DIRECT])
def test_research_administrator_is_not_inferred(
    stated: PublicEndOfService | None,
) -> None:
    """Preserve employer-administered treatment and do not assume INPS."""
    inp = _input(_NEW, stated, agreement="enti-ricerca-aran")
    request, issue = with_public_regime(
        inp.calculation_request(), load_ccnl(inp.employment.ccnl_id).meta
    )
    assert request.public_end_of_service is stated
    assert issue is not None
    assert issue.code == "public_tfr_administrator_varies"


def test_post_cutoff_tfs_is_refused() -> None:
    """An explicit post-cutoff permanent TFS is not possible."""
    inp = _input(_NEW, _TFS)
    with pytest.raises(InvalidInputError, match="hire date"):
        with_public_regime(
            inp.calculation_request(), load_ccnl(inp.employment.ccnl_id).meta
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


@pytest.mark.parametrize("stated", [None, _TFS])
def test_police_does_not_use_the_contractual_hire_date_rule(
    stated: PublicEndOfService | None,
) -> None:
    """The known date of a public-law hire does not establish a regime."""
    inp = _input(_NEW, stated, agreement="forze-polizia-ordinamento-civile")
    request, issue = with_public_regime(
        inp.calculation_request(), load_ccnl(inp.employment.ccnl_id).meta
    )
    assert request.public_end_of_service is stated
    assert issue is None


def test_tfs_validation_rejects_only_the_incompatible_regime() -> None:
    """A stated TFS must not conflict with a known obligation to use TFR."""
    _check_tfs(_TFS, requires_tfr=False)
    _check_tfs(_INPS, requires_tfr=True)
    with pytest.raises(InvalidInputError, match="requires TFR"):
        _check_tfs(_TFS, requires_tfr=True)


@pytest.mark.parametrize(
    ("agreement", "expected"),
    [("istruzione-ricerca-aran", "97.80"), ("universita-aran", "0")],
)
def test_only_useful_classified_allowances_enter_the_extra_base(
    agreement: str, expected: str
) -> None:
    """Count CIA, skip TFR-excluded RPD and leave Ateneo in the common base."""
    monthly = TimeSeries(
        periods=(ValidityPeriod(valid_from=_OLD, valid_until=None, value=Decimal(0)),)
    )
    chain = MonthlyPayChain(
        Decimal("1688.33"),
        Decimal(0),
        (
            (
                Allowance(code="CIA", description="CIA", monthly=monthly),
                Decimal("97.80"),
            ),
            (
                Allowance(
                    code="RPD_0", description="RPD", monthly=monthly, tfr_relevant=False
                ),
                Decimal("205.10"),
            ),
            (
                Allowance(code="IND_ATENEO", description="Ateneo", monthly=monthly),
                Decimal("120.00"),
            ),
        ),
    )
    assert tfr_only_pay(chain, load_ccnl(agreement).meta) == Decimal(expected)
