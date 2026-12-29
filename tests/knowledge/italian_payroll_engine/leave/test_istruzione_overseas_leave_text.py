"""Overseas school leave under the signed 2007 agreement, Art. 105."""

from decimal import Decimal

import pytest

from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_overseas_school_earns_four_days_in_march() -> None:
    """Art. 105 c. 1, pp. 94-95: 48 working days yearly / 12 = 4 days."""
    overseas = commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code="DOCENTE_SECONDARIA",
        roles=frozenset({"overseas_school"}),
    )
    local = commercio_run(
        ccnl_id="istruzione-ricerca-aran", level_code="DOCENTE_SECONDARIA"
    )

    def accrued(result: PeriodResult) -> Decimal:
        return next(
            b.accrued for b in result.leave_balances if b.bucket.value == "ferie"
        )

    assert accrued(overseas) == Decimal(48) / 12
    assert accrued(local) == Decimal(32) / 12
