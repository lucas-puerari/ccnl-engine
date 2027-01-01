"""Somma esente of a run: share, conguaglio and recovery (L. 207/2024 art. 1)."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.integration.italian_payroll_engine.period.builders import (
    account_total,
    period_request,
)

_ZERO = Decimal(0)


def test_somma_esente_posted_to_credits() -> None:
    """low-income worker must have CREDITS > 0 from somma_esente.

    Source: L. 160/2019 art. 1 co. 3.  Worker: acconciatura-estetica level 3,
    annual reddito ≈ 19,136 EUR < 28,000 EUR threshold.
    Expected: CREDITS > 0 in any period.
    """
    result = calculate_period(
        period_request(
            month=6, ccnl="acconciatura-estetica-confartigianato", level="3"
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    tax_credits = account_total(result, AccountKind.CREDITS)
    assert tax_credits > _ZERO, (
        f"CREDITS for a low-income worker (acconciatura-estetica level 3) must "
        f"be > 0 due to the somma_esente credit (L. 160/2019); got {tax_credits}.  "
        "calculate_period posts only trattamento_integrativo to CREDITS and "
        "ignores the somma_esente component from TaxComputation."
    )
