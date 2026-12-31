"""Pay clauses carried forward from the signed Sanità CCNL of 21 May 2018."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION
from italian_payroll_engine.events import AbsenceEvent, LeaveBucket
from italian_payroll_engine.inputs import (
    IndividualElement,
    LeaveBalance,
    WorkerCategory,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.sanita_cases import run as sanita_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


pytestmark = pytest.mark.census("sanita-aran")


def _run(
    *events: AbsenceEvent | ArrearsEvent,
    roles: frozenset[str] = frozenset(),
    individual_elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=roles,
        individual_elements=individual_elements,
    )


def test_legacy_allowance_and_absorption() -> None:
    """Art. 23 c. 5 p. 34: EUR 1,678.48/13 before absorption."""
    basic = _run(roles=frozenset({"legacy_coordination"}))
    assert gross_before_public_tfr(basic) == Decimal("2303.38")
    medium = _run(roles=frozenset({"legacy_coordination", "incarico_medio"}))
    assert gross_before_public_tfr(medium) == Decimal("2405.04")


def test_paid_precautionary_days_are_credited_once_to_the_sanction() -> None:
    """Art. 67 cc. 1-3 p. 80: five pending days keep EUR 2,298.21.

    A final three-day sanction credits the three days already served. The
    other two remain paid: 2,298.21 - 3 x 2,298.21/26 = EUR 2,033.03.
    """
    reason = "paid_precautionary_suspension"
    first, last = date(2026, 3, 2), date(2026, 3, 6)
    pending = sanita_run(
        3,
        AbsenceEvent(first, Decimal(36), end_date=last, working_days=5, reason=reason),
    )
    final = sanita_run(
        3,
        AbsenceEvent(
            first,
            Decimal("21.6"),
            end_date=date(2026, 3, 4),
            working_days=3,
            reason=DISCIPLINARY_SUSPENSION,
            no_pay_due=True,
        ),
        AbsenceEvent(
            date(2026, 3, 5),
            Decimal("14.4"),
            end_date=last,
            working_days=2,
            reason=reason,
        ),
    )

    assert pending.unpaid_absence_deduction == 0
    assert gross_before_public_tfr(pending, paid=True) == Decimal("2298.21")
    assert final.unpaid_absence_deduction == Decimal("265.18")
    assert gross_before_public_tfr(final, paid=True) == Decimal("2033.03")


def test_criminal_clearance_posts_declared_arrears() -> None:
    """Art. 68 c. 8 PDF p. 81: EUR 900 due less EUR 400 paid leaves EUR 500."""
    result = _run(
        ArrearsEvent(
            date(2026, 3, 10), Decimal(500), reference_period=PeriodId(2026, 2)
        )
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "contract_renewal_arrears"
    ] == [Decimal(500)]


def test_unrecovered_lateness_deducts_accessories_too() -> None:
    """Art. 27 c. 9 p. 42: two hours x (2,174.27 + 103.29)/156 = 29.20."""
    late = AbsenceEvent(
        date(2026, 3, 10), Decimal(2), no_pay_due=False, suspends_accrual=False
    )
    result = _run(late, roles=frozenset({"rischio_radiologico"}))
    assert result.unpaid_absence_deduction == Decimal("29.20")


def test_mobility_keeps_imported_leave_without_cashout() -> None:
    """Art. 35 c. 7 p. 53: 120 imported twelfths remain ten days, not cash."""
    imported = LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(120), Decimal(0))
    result = sanita_run(3, leave=(imported,))
    assert imported in result.leave_balances
    assert gross_before_public_tfr(result) == Decimal("2298.21")


@pytest.mark.parametrize(
    ("level", "ordinary", "protected"),
    [("OPERATORI", "1822.95", "1884.49"), ("ASSISTENTI", "2004.14", "2081.06")],
    ids=["operator", "assistant"],
)
def test_revoked_lower_area_assignment_adds_one_protected_differential(
    level: str, ordinary: str, protected: str
) -> None:
    """Art. 22 c. 13 p. 33 and Table E p. 167: use 800/13 or 1,000/13.

    March: 1,795.45 + 17.95 + 9.55 + 61.54 for an operator;
    1,913.48 + 19.13 + 71.53 + 76.92 for an assistant.
    A later EUR 40 progression does not absorb either personal amount.
    """
    roles = frozenset({"reorganization_without_assignment"})
    initial = sanita_run(3, level=level, roles=frozenset())
    retained = sanita_run(3, level=level, roles=roles)
    increased = sanita_run(
        3, level=level, roles=roles, elements=(IndividualElement("dep", Decimal(40)),)
    )

    assert gross_before_public_tfr(initial) == Decimal(ordinary)
    assert gross_before_public_tfr(retained) == Decimal(protected)
    assert gross_before_public_tfr(increased) == Decimal(protected) + 40


def test_pay_after_certified_return_from_probation_restores_previous_elements() -> None:
    """Art. 25 c. 9 p. 37: certified reinstatement restores the former profile.

    In the origin employer's March payroll the former nurse returns at
    EUR 2,298.21 + 92.31 earned DEP + 35.00 personal balance = EUR 2,425.52.
    Starting the old profile afresh would lose EUR 127.31.
    """
    roles = frozenset({"infermiere"})
    allowance = IndividualElement(
        "personal_balance", Decimal(35), absorbable=True, as_of=date(2026, 3, 1)
    )
    differential = IndividualElement("dep", Decimal("92.31"))
    initial = _run(roles=roles)
    restored = _run(roles=roles, individual_elements=(differential, allowance))

    assert gross_before_public_tfr(initial) == Decimal("2298.21")
    assert gross_before_public_tfr(restored) == Decimal("2425.52")


def test_same_area_profile_replaces_allowances_but_keeps_differential() -> None:
    """Art. 18 c. 3 p. 29: replace EUR 123.94 by 51.97, keep EUR 92.31 DEP."""
    differential = IndividualElement("dep", Decimal("92.31"))
    before = _run(roles=frozenset({"infermiere"}), individual_elements=(differential,))
    after = _run(
        roles=frozenset({"fisioterapista"}), individual_elements=(differential,)
    )
    assert gross_before_public_tfr(before) == Decimal("2390.52")
    assert gross_before_public_tfr(after) == Decimal("2318.55")
