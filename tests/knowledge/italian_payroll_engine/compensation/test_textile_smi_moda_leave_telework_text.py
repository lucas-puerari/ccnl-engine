"""SMI signed clauses: 2022 pp. 64, 74-75; 2024 Protocollo 12 p. 39.

At level 3 the March 2026 base is EUR 1,853.17. Eight hours of
ordinary weekday overtime pay 8 x 1853.17 / 173 x 1.35 = EUR 115.69;
unmeasured telework instead pays zero. A day's marrow testing leave
preserves EUR 1853.17 rather than deducting 8 x 1853.17 / 176 = EUR 84.24.
The parental month retains EUR 1853.17 / 13.5 = EUR 137.27 TFR;
there is no IVS base for a month of unpaid leave to subtract the 0.5%
worker contribution. The renewal counts it toward every indirect accrual.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    InailCoverage,
    NoPensionFund,
    Permanent,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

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


def test_parental_accrual_changes_at_renewal() -> None:
    """a4: old TFR-only rule ends at 2025; new rule retains all accrual."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    assert work.absence_rules is not None
    rules = {r.reason: r for r in work.absence_rules.reasons}
    old = rules["parental_leave_tfr_only"]
    new = rules["parental_leave_all_accrual"]
    assert old.suspends_accrual
    assert old.valid_until == date(2025, 1, 1)
    assert new.accrues_unpaid
    assert new.tfr_accrues
    assert not new.suspends_accrual


def test_parental_absence_accrues_all_institutes() -> None:
    """a4: 1853.17 / 13.5 = EUR 137.27 TFR; / 12 = EUR 154.43 thirteenth.

    One month earns 20 / 12 ferie days, 56 / 12 ROL hours and 32 / 12
    ex-festivita hours (balances store these annual amounts in twelfths).
    """
    event = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=26,
        no_pay_due=True,
        reason="parental_leave_all_accrual",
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
    assert ferie.accrued_twelfths == Decimal(20)
    balances = {
        b.bucket: b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
    }
    assert balances[LeaveBucket.ROL] == Decimal(56)
    assert balances[LeaveBucket.EX_FESTIVITA] == Decimal(32)
    window = result.closing_state.accrual.extra_month_windows[0]
    assert window.matured == Decimal(3)
    assert not window.non_accruing_days
    assert window.weighted == Decimal(3)
