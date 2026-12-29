"""SMI signed clauses: 2022 pp. 64, 74-75; 2024 Protocollo 12 p. 39.

At level 3 the March 2026 base is EUR 1,853.17. Eight hours of
ordinary weekday overtime pay 8 x 1853.17 / 173 x 1.35 = EUR 115.69;
unmeasured telework instead pays zero. A day's marrow testing leave
preserves EUR 1853.17 rather than deducting 8 x 1853.17 / 176 = EUR 84.24.
The parental month retains EUR 1853.17 / 13.5 = EUR 137.27 TFR;
there is no IVS base for a month of unpaid leave to subtract the 0.5%
worker contribution. It accrues no extra month or ferie.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import EmployerProfile, Employment, Headcount
from ccnl_engine.events import AbsenceEvent, OvertimeEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    InailCoverage,
    NoPensionFund,
    Permanent,
)
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(
    *, roles: frozenset[str] = frozenset(), started: date = date(2025, 1, 1)
) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        roles=roles,
        seniority=new_hire(2025),
        employment_period=EmploymentPeriod(started, None),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def test_annual_bilateral_fund() -> None:
    """Protocollo 12: EUR 5 employer and EUR 1 worker for January 1 staff."""
    employer = EmployerProfile(
        inail_rate=InailCoverage.NOT_APPLICABLE,
        provincial_pay_element=False,
        headcount=Headcount(50),
        contractual_funds=frozenset({"ente_bilaterale_moda"}),
    )
    for started, month, expected in (
        (date(2025, 12, 31), 1, (Decimal("5.00"), Decimal("1.00"))),
        (date(2025, 12, 31), 2, ()),
        (date(2026, 1, 1), 1, (Decimal("5.00"), Decimal("1.00"))),
        (date(2026, 1, 2), 1, ()),
    ):
        result = regular_period(
            employment=_worker(started=started),
            employer=employer,
            year=2026,
            month=month,
        )
        assert (
            tuple(
                item.amount
                for item in result.pay_items
                if item.item_id.startswith("ente_bilaterale_moda_")
            )
            == expected
        )


def test_marrow_donor_testing_leave() -> None:
    """Art. 55: the hours necessary for eligibility tests remain paid."""
    event = AbsenceEvent(
        date(2026, 3, 10), Decimal(8), reason="marrow_donor_testing", no_pay_due=False
    )
    result = regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=3, events=(event,)
    )
    assert result.period_gross == Decimal("1853.17")
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("0.00")]


def test_unmeasured_teleworker_overtime() -> None:
    """Art. 42(6): no base hour or premium for unmeasured telework."""
    event = OvertimeEvent(date(2026, 3, 10), Decimal(8))
    excluded = regular_period(
        employment=_worker(roles=frozenset({"teleworker_unmeasured"})),
        year=2026,
        month=3,
        events=(event,),
    )
    ordinary = regular_period(employment=_worker(), year=2026, month=3, events=(event,))
    assert (
        sum((i.amount for i in excluded.pay_items if "_evt0" in i.item_id), Decimal(0))
        == 0
    )
    assert sum(
        (i.amount for i in ordinary.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("115.69")


def test_parental_absence_keeps_tfr_alone() -> None:
    """Art. 56: no indirect accrual, but TFR on the deducted wage."""
    event = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=26,
        no_pay_due=True,
        reason="parental_leave_tfr_only",
    )
    result = regular_period(employment=_worker(), year=2026, month=3, events=(event,))
    assert [i.amount for i in result.pay_items if i.item_id.startswith("tfr_")] == [
        Decimal("137.27")
    ]
    ferie = next(
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    )
    assert ferie.accrued_twelfths == 0
