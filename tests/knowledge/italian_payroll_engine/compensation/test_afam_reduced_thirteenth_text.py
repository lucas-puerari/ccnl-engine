"""AFAM 2005 art. 67(6), p. 54: reduced pay reduces the thirteenth rateo."""

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("afam-aran")


def test_afam_half_rateo() -> None:
    """Art. 67(6) p. 54; table D2 p. 32: 1,523.83/24 = EUR 63.49."""
    full = run(
        "thirteenth",
        12,
        ccnl="afam-aran",
        employment={"level_code": "OPERATORE"},
        facts={"thirteenth_reduced_ratei": Decimal(0)},
    )
    half = run(
        "thirteenth",
        12,
        ccnl="afam-aran",
        employment={"level_code": "OPERATORE"},
        facts={"thirteenth_reduced_ratei": Decimal("0.5")},
    )
    assert full.period_gross - half.period_gross == Decimal("63.49")
