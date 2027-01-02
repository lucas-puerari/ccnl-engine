"""Required facts and exclusions for preferential tax regimes."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.regime.models import (
    EmployerActivity,
    EmploymentSector,
    SubstituteTaxRegime,
)
from italian_payroll_engine.regime.requirement.rules import (
    RegimeFacts,
    ineligibility,
    missing_facts,
    worker_facts_of,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import Bracket
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules

if TYPE_CHECKING:
    from italian_payroll_engine.regime.models import PreferentialTaxRegime

_RULES = load_variable_pay_rules(2026)
_BRACKETS = (Bracket(Decimal(28_000), Decimal("0.23")), Bracket(None, Decimal("0.33")))
_BIENNIO = (Decimal(40_000), Decimal(30_000))


def _request(prior_year: PriorYearTaxFacts) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(2026, 7),
        payment_date=date(2026, 7, 28),
        ccnl_id="turismo-federalberghi",
        level_code="4",
        employer=EmployerProfile(
            headcount=Headcount(20), activity=EmployerActivity.TOURISM
        ),
        sector=EmploymentSector.PRIVATE,
        prior_year=prior_year,
    )


@pytest.mark.parametrize(
    ("regime", "signing", "expected"),
    [
        pytest.param(
            _RULES.rinnovo,
            None,
            (("agreement_signing_date_unknown", "agreement_signed_on"),),
            id="renewal-requires-signing-date-by-default",
        ),
        pytest.param(_RULES.rinnovo, False, (), id="minimum-pay-has-no-signing-event"),
        pytest.param(
            _RULES.notte_festivi_turni,
            None,
            (("activity_unknown", "activity"),),
            id="activity-required-when-some-activities-are-excluded",
        ),
    ],
)
def test_missing_facts_names_the_fields_the_caller_can_supply(
    regime: PreferentialTaxRegime,
    signing: bool | None,
    expected: tuple[tuple[str, str], ...],
) -> None:
    """Report an undeclared requirement only when it applies."""
    facts = RegimeFacts(prior_income=Decimal(20_000), sector=EmploymentSector.PRIVATE)
    actual = (
        missing_facts(regime, facts)
        if signing is None
        else missing_facts(regime, facts, signing=signing)
    )
    assert actual == expected


@pytest.mark.parametrize(
    ("signed_on", "expected"),
    [
        (date(2023, 12, 31), "agreement_signed_outside_window"),
        (date(2024, 1, 1), None),
        (date(2026, 12, 31), None),
        (date(2027, 1, 1), "agreement_signed_outside_window"),
    ],
)
def test_renewal_signing_window_includes_both_bounds(
    signed_on: date, expected: str | None
) -> None:
    """Only a signature outside 2024-2026 disqualifies the renewal."""
    facts = RegimeFacts(agreement_signed_on=signed_on)
    assert ineligibility(_RULES.rinnovo, facts, 2026) == expected


def test_tourism_is_excluded_from_night_shift_substitute_tax() -> None:
    """The activity exclusion sends tourism supplements to ordinary taxation."""
    facts = RegimeFacts(activity=EmployerActivity.TOURISM)
    assert (
        ineligibility(_RULES.notte_festivi_turni, facts, 2026)
        == "employer_activity_excluded"
    )


def test_worker_facts_preserve_declared_eligibility_inputs() -> None:
    """Keep the employer activity, worker declarations and withholding status."""
    request = _request(
        PriorYearTaxFacts(
            employment_income=Decimal(20_000),
            waived_regimes=frozenset({SubstituteTaxRegime.RINNOVO}),
            special_supplement_requested=True,
        )
    )
    assert worker_facts_of(request, withholding_agent=False) == RegimeFacts(
        prior_income=Decimal(20_000),
        sector=EmploymentSector.PRIVATE,
        activity=EmployerActivity.TOURISM,
        waived_regimes=frozenset({"rinnovo"}),
        withholding_agent=False,
        special_supplement=True,
    )


@pytest.mark.parametrize(
    ("biennio", "brackets", "expected"),
    [
        # Half of EUR 70,000 is EUR 35,000. Tax is 28,000 * 23% + 7,000 * 33%
        # = EUR 8,750, giving an average rate of 8,750 / 35,000 = 25%.
        (_BIENNIO, _BRACKETS, Decimal("0.25")),
        (None, _BRACKETS, None),
        (_BIENNIO, (), None),
    ],
)
def test_worker_facts_set_arrears_rate_only_with_income_and_brackets(
    biennio: tuple[Decimal, Decimal] | None,
    brackets: tuple[Bracket, ...],
    expected: Decimal | None,
) -> None:
    """Separate taxation uses the average rate on half the two-year income."""
    request = _request(PriorYearTaxFacts(net_income_biennio=biennio))
    assert worker_facts_of(request, True, brackets).arrears_rate == expected
