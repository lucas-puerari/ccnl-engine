"""Commercio Confcommercio arts. 58 and 109, Fon.Te. in the 2026 text.

Art. 109 (PDF p. 106): the employer pays 1.55% of the pay that counts for
the TFR, the worker at least 0.55%, the 22 EUR of the quota associativa
within them.  Art. 58 (PDF p. 77): for an apprentice the employer pays
1.05% of the same base, the quota included.

Art. 81 (PDF p. 92), the contratto di sostegno all'occupazione: "pari per
tutta la durata del contratto all'1,05%", and "in caso di trasformazione a
tempo indeterminato per i primi 24 mesi".  Level VII, March 2026, on a base
of 1,434.83: 15.07 of the employer in place of 22.24.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import FixedTerm, PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_FUNDS = load_ccnl("commercio-confcommercio").parameters.employer_funds
_FONTE = next(f for f in _FUNDS if f.code == "FONTE")
_DAY = date(2026, 6, 1)


@pytest.mark.census("commercio-confcommercio")
def test_the_rates_of_art_109() -> None:
    """1.55% employer, 0.55% worker minimum, on the TFR base."""
    assert _FONTE.rate.value_at(_DAY) == Decimal("0.0155")
    assert _FONTE.employee_min_rate is not None
    assert _FONTE.employee_min_rate.value_at(_DAY) == Decimal("0.0055")
    assert _FONTE.contribution_base == "tfr_base"


@pytest.mark.census("commercio-confcommercio")
def test_the_apprentice_rate_of_art_58() -> None:
    """1.05% employer for the whole apprenticeship."""
    assert _FONTE.apprentice_rate is not None
    assert _FONTE.apprentice_rate.value_at(_DAY) == Decimal("0.0105")


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("support", "employer"), [(True, "15.07"), (False, "22.24")], ids=["support", "no"]
)
def test_the_support_contract_of_art_81(employer: str, *, support: bool) -> None:
    """1.05% on the contract stated as one of sostegno all'occupazione."""
    enrolment = PensionFundEnrolment(
        fund_code="FONTE",
        employee_rate=Decimal("0.0055"),
        tfr_to_fund=True,
        enrolled_on=date(2025, 1, 1),
    )
    result = commercio_run(
        level_code="7",
        contract_type=FixedTerm(),
        pension_fund=replace(enrolment, support_contract=support),
    )

    assert amounts(result, "pension_fund_employer") == [Decimal(employer)]
