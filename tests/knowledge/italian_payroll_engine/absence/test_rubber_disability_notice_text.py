"""2025 renewal Art. 39 c. 8, signed PDF p. 33.

"certificata ai sensi degli articoli 3 e 5 della Legge n. 104/1992 e/o
computati/e ai sensi della Legge n. 68/1999, e comunicata al datore di
lavoro": both certification and communication are required.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.worker.models import disabled_of

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_communicated_certified_disability_is_a_caller_fact() -> None:
    """D January 2026: half of EUR 2,162.08 / 26 = EUR 41.58/day.

    This is the declared extra-month pay reading, not an automatic award
    without certification and communication to the firm.
    """
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    sick = work.sickness_rules
    assert sick is not None
    assert sick.cumulation is not None
    disability = sick.cumulation.disability
    assert disability is not None
    assert disabled_of(frozenset()) is False
    assert disabled_of(frozenset({"certified_disability"})) is True
    assert disability.extra_days(0, date(2026, 1, 1)) == 61
    assert (Decimal("2162.08") / 52).quantize(Decimal("0.01")) == Decimal("41.58")
    assert sick.provenance is not None
    words = sick.provenance.transformation
    assert words is not None
    assert "AND communicated to the employer" in words
