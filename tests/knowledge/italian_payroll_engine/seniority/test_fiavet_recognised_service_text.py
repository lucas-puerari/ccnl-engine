"""Fiavet signed 2019 arts. 156, 173, 182, 183 and 200, pp. 60-77."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    MilitaryRecallEvent,
    NoticeIndemnityEvent,
    TerminationTFREvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    TfrFundBalance,
    WorkerCategory,
)
from italian_payroll_engine.seniority.earned.models import EarnedIncrements
from tests.knowledge.italian_payroll_engine.termination.builders import decision
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
_RECORDS = SenioritySource.EMPLOYER_RECORDS
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("hired", "expected"), [(date(1990, 4, 30), "264.40"), (date(1990, 5, 1), "198.30")]
)
def test_1990_cohort_keeps_eight_triennial_steps(hired: date, expected: str) -> None:
    """The worker turned 18 in 1991; every step matured after July 1993."""
    service = SeniorityFact(0, hired, _RECORDS, birth_date=date(1973, 5, 1))
    result = run(
        "regular", 3, ccnl=_AGREEMENT, hired=hired, employment={"seniority": service}
    )
    assert result.period_gross - Decimal("1640.69") == Decimal(expected)


def test_revalued_legacy_steps_follow_the_certified_payroll_amount() -> None:
    """One historical EUR 26.34 step and seven EUR 33.05 steps total EUR 257.69."""
    hired = date(1990, 4, 30)
    service = SeniorityFact(
        429, date(2026, 1, 31), _RECORDS, earned=EarnedIncrements(8, Decimal("257.69"))
    )
    result = run(
        "regular", 3, ccnl=_AGREEMENT, hired=hired, employment={"seniority": service}
    )
    assert result.period_gross == Decimal("1898.38")


def test_tuberculosis_service_credit_preserves_the_next_increment() -> None:
    """180 days Aug 4-Jan 30 preserve March step EUR 33.05; do not credit more."""
    hired = date(2023, 2, 1)
    credited = SeniorityFact(37, date(2026, 3, 1), _RECORDS)
    without = SeniorityFact(31, date(2026, 3, 1), _RECORDS)
    present = run(
        "regular", 3, ccnl=_AGREEMENT, hired=hired, employment={"seniority": credited}
    )
    excluded = run(
        "regular", 3, ccnl=_AGREEMENT, hired=hired, employment={"seniority": without}
    )
    assert excluded.period_gross == Decimal("1640.69")
    assert present.period_gross == Decimal("1673.74")


def test_recall_counts_for_notice_and_increments_not_extra_months() -> None:
    """March recall retains 61 months and one step; full 30-day notice EUR 1952.70."""
    hired, last = date(2021, 2, 1), date(2026, 3, 31)
    recalled = MilitaryRecallEvent(date(2026, 3, 1), last)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        hired=hired,
        ended=last,
        events=(recalled, NoticeIndemnityEvent(last)),
        employment={"category": WorkerCategory.IMPIEGATO},
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("1952.70")
    assert result.unpaid_absence_deduction == Decimal("1673.74")
    assert [m.months for m in result.extra_months] == [Decimal(2), Decimal(8)]


def test_compulsory_service_preserves_tfr_revaluation_but_not_accrual() -> None:
    """January revalues EUR 1000 x 0.3625% less 17% = EUR 3.01.

    No TFR accrues on current wages. Only July-December fourteenth ratei
    (EUR 820.35 / 13.5 less EUR 4.10 IVS offset) add EUR 56.67 on exit.
    """
    hired, last = date(2025, 1, 1), date(2026, 1, 31)
    service = AbsenceEvent(
        date(2026, 1, 1),
        Decimal(176),
        end_date=last,
        working_days=22,
        reason="compulsory_military_service",
        no_pay_due=True,
    )
    result = run(
        "regular",
        1,
        ccnl=_AGREEMENT,
        hired=hired,
        ended=last,
        events=(service, TerminationTFREvent(last)),
        employment={"tfr_fund": TfrFundBalance(2025, Decimal(1000))},
    )
    (settlement,) = [
        d
        for d in result.decisions
        if d.capability == "termination_tfr"
        and d.reason_code in {"tfr_due", "revaluation_pending"}
    ]
    assert result.unpaid_absence_deduction == Decimal("1640.69")
    assert settlement.inputs["run_quota"] == Decimal("56.67")
    assert settlement.inputs["revaluation"] == Decimal("3.01")
    assert settlement.amount == Decimal("1059.68")


@pytest.mark.parametrize(
    ("credit", "expected"), [(None, "1276.09"), (36, "1914.14"), (48, "1914.14")]
)
def test_certified_conventional_service_increases_notice_up_to_36_months(
    credit: int | None, expected: str
) -> None:
    """26 actual months plus 36 attested months raises 20 days to 30 days."""
    hired, last = date(2024, 1, 1), date(2026, 3, 10)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        hired=hired,
        period=EmploymentPeriod(hired, last, TerminationCause.DISMISSAL, False),
        events=(
            NoticeIndemnityEvent(last, conventional_seniority_months=credit),
            TerminationTFREvent(last, Decimal(750), separate_tax_rate=Decimal("0.23")),
        ),
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal(expected)
    assert amount(result, "_evt1") == Decimal(750)
