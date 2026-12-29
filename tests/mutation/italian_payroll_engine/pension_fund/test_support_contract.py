"""DMO art. 70 c. 8: Fon.Te. at 1.05% for a sostegno all'occupazione contract.

"La contribuzione a carico del datore di lavoro per il Fondo contrattuale di
previdenza complementare è pari per tutta la durata del contratto all'1,05%
[...] anche in caso di trasformazione a tempo indeterminato per i primi
ventiquattro mesi" (Testo Unico 2025, PDF p. 29); the ordinary rate is 1.55%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.rules import resolve_terms
from tests.mutation.italian_payroll_engine.pension_fund.test_rules import _RULES

_DMO = load_ccnl("dmo-federdistribuzione")
_DAY = date(2026, 3, 1)


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(
    ("support", "rate", "unknown"),
    [(True, "0.0105", False), (False, "0.0155", False), (None, "0.0155", True)],
    ids=["support", "ordinary", "unstated"],
)
def test_the_support_contract_rate(
    support: bool | None,
    rate: str,
    unknown: bool,
) -> None:
    """Stated: 1.05%; not: 1.55%; unstated: 1.55% with the fact missing."""
    enrolment = PensionFundEnrolment(
        "FONTE", Decimal("0.0055"), tfr_to_fund=True, support_contract=support
    )
    terms = resolve_terms(_DMO, enrolment, None, _DAY, _RULES, apprentice=False)
    assert terms.employer_rate == Decimal(rate)
    assert terms.support_contract_unknown is unknown


def test_the_support_contract_is_a_bool() -> None:
    """A non-bool statement is refused."""
    with pytest.raises(InvalidInputError, match="support_contract"):
        PensionFundEnrolment(
            "FONTE",
            Decimal("0.0055"),
            tfr_to_fund=True,
            support_contract="yes",  # type: ignore[arg-type]
        )
