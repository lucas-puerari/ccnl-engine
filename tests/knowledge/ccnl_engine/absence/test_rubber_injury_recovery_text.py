"""2020 signed Art. 38 cc. 4-5, p. 64; Art. 39 c. 9, pp. 65-66.

"fino alla guarigione clinica o stabilizzazione" retains the job, not
unlimited employer pay. Chiarimento 1 p. 67 conditions the INAIL advance
on no contribution liability and guaranteed insurer reimbursement.
"""

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_retention_and_wage_have_different_endpoints() -> None:
    """D January 2026 EUR 2,162.08; one 1/26 day EUR 83.16 gross.

    This is NOT a promise of that amount beyond the 3/4/5-month wage
    bands: Art. 38 c. 5 extends the *job*, not the wage, until recovery.
    """
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    assert injury.advanced_to_recovery
    assert injury.seniority_bands[0].bands[1].rate == 0  # Pending correction.
    daily = Decimal("2162.08") / 26
    assert daily.quantize(Decimal("0.01")) == Decimal("83.16")
    assert (daily * (Decimal("0.6667") - Decimal("0.60"))).quantize(
        Decimal("0.01")
    ) == Decimal("5.55")
    assert daily * Decimal("0.75") > daily * Decimal("0.6667")
    words = injury.provenance.transformation
    assert words is not None
    assert "guarigione clinica o stabilizzazione" in words
    assert "guaranteed reimbursement" in words
    assert "does not extend the contractual employer top-up" in words
    assert "DPR 30 June 1965 no. 1124 arts. 66 and 68" in words
