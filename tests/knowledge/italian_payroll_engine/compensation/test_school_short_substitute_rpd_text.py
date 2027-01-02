"""Short substitute RPD and the narrower signed CIA entitlement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_short_substitute_rpd_uses_thirtieths() -> None:
    """2003 art. 81 c. 3 p. 72; GU 212/1999 S.O. 171 art. 25 c. 5 pp. 23-24.

    The RPD referral imports payment method: ten days x 205.10 / 30 = 68.37.
    Disputed nonpayment in practice is notified, without withholding pay.
    """
    result = commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code="DOCENTE_SECONDARIA",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"school_short_appointment"}),
        contract_type=FixedTerm(naspi_exclusion=NaspiExclusion.PUBLIC_ADMINISTRATION),
        employment_period=EmploymentPeriod(date(2026, 3, 22), date(2026, 4, 17)),
        payment_date=date(2026, 3, 31),
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("allowance_RPD_0")
    ] == [Decimal("68.37")]
    assert [
        (i.code, i.blocks)
        for i in result.issues
        if i.code == "allowance_payment_reading"
    ] == [("allowance_payment_reading", False)]
