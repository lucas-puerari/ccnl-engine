"""Servizi ambientali: the permits "con decorrenza della retribuzione globale".

C1 hired in 2014, September 2026: 2148.77 + 69.73 + 10.33 + 50.00 = 2278.83.  A
paid day takes off nothing and leaves the TFR, the extra months and the leave as
they are.

The days and hours of each permit in a year are for the caller to count; the
run refuses only an absence longer than the clause in one go (art. 40: fifteen
calendar days, seven paid in probation).

Art. 39 c. 2 (p. 112): a Sunday at the polling station is one more share of the
monthly pay.  Art. 42 c. 9 (p. 117): training outside the shift at the plain
hour, 2218.50 / 169.  Art. 46 a) (pp. 128-129): the permits of L. 104/1992 on
the global pay.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    LeaveHours,
    PollingDutyEvent,
    TrainingHoursEvent,
)
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.igiene_cases import payslip, worker

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_DAY = date(2026, 9, 8)


def _permit(reason: str | None, hours: str, days: int = 1) -> AbsenceEvent:
    return AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=_DAY + timedelta(days - 1),
        reason=reason,
        no_pay_due=reason is None,
        suspends_accrual=False,
    )


def _tfr(result: PeriodResult) -> list[Decimal | None]:
    return [d.amount for d in result.decisions if d.capability == "tfr"]


@pytest.mark.parametrize(
    ("reason", "hours", "days"),
    [
        ("bereavement_or_serious_illness", "24", 3),
        ("birth_of_a_child", "8", 1),
        ("court_witness", "8", 1),
        ("elected_office", "4", 1),
        ("job_search_in_notice", "4", 1),
        ("marriage_leave", "88", 15),
        ("marriage_leave_in_probation", "40", 7),
        ("marrow_donor_tests", "8", 1),
        ("rsu_election_commission", "4", 1),
        ("rsu_polling_station", "24", 3),
        ("safety_representative", "12", 2),
        ("safety_representative_training", "38", 7),
        ("shift_break", "7", 21),
        ("study_exam", "96", 16),
        ("study_exam_appendix_b", "16", 2),
        ("study_hours_appendix_b", "16", 2),
        ("union_assembly", "2", 1),
        ("union_governing_body", "8", 1),
        ("union_officer", "8", 1),
        ("union_representative", "8", 1),
        ("union_secondment", "120", 21),
    ],
)
def test_a_paid_permit_keeps_the_month_whole(
    reason: str, hours: str, days: int
) -> None:
    """Each clause is quoted in ``work_rules.absence_rules.reasons``."""
    plain = payslip(9)
    paid = payslip(9, None, _permit(reason, hours, days))
    unpaid = payslip(9, None, _permit(None, hours, days))
    assert paid.paid_gross == plain.paid_gross == Decimal("2278.83")
    assert paid.period_net == plain.period_net
    assert paid.leave_balances == plain.leave_balances
    assert paid.extra_months == plain.extra_months
    assert _tfr(paid) == _tfr(plain)
    assert unpaid.paid_gross < plain.paid_gross


def test_study_hours_use_individual_hourly_pay() -> None:
    """Art. 41 A c. 10 p. 114: "ore feriali diurne della retribuzione individuale".

    Arts. 27 c. 3 p. 91 and 28 c. 2 p. 97: two hours of (2,080.19 + 100)
    over 169 are 25.80, excluding EDR and integrativa. The permit pays both hours.
    """
    person = worker(
        "C2s",
        date(2026, 2, 1),
        individual_elements=(IndividualElement("superminimo", Decimal(100)),),
    )
    paid = payslip(9, person, _permit("study_hours", "2"))
    unpaid = payslip(9, person, _permit(None, "2"))
    decision = next(d for d in paid.decisions if d.capability == "absence")
    assert decision.inputs["hourly_base_monthly"] == Decimal("2180.19")
    assert decision.inputs["quota_divisor"] == Decimal(169)
    assert paid.paid_gross - unpaid.paid_gross == Decimal("25.80")
    assert paid.paid_gross == payslip(9, person).paid_gross


@pytest.mark.parametrize(
    ("reason", "days"),
    [
        ("birth_of_a_child", 2),
        ("marriage_leave", 16),
        ("marriage_leave_in_probation", 8),
    ],
)
def test_a_day_past_the_clause_is_refused(reason: str, days: int) -> None:
    """Pp. 113 and 198: one, fifteen and seven days in one go."""
    with pytest.raises(InvalidInputError, match=f"not the {days} stated"):
        payslip(9, None, _permit(reason, "48", days))


def test_a_sunday_at_the_polling_station() -> None:
    """P. 112: "in aggiunta alla ordinaria retribuzione mensile", 2278.83 / 26."""
    sunday = (date(2026, 9, 13),)
    plain, paid, rested = (
        payslip(9, None, *events)
        for events in (
            (),
            (PollingDutyEvent(sunday, compensatory_rest=False),),
            (PollingDutyEvent(sunday, compensatory_rest=True),),
        )
    )
    assert paid.period_gross - plain.period_gross == Decimal("87.65")
    assert rested.period_gross == plain.period_gross


def test_training_outside_the_shift() -> None:
    """P. 117: ten hours "senza diritto alla maggiorazione", 131.27."""
    paid = payslip(9, None, TrainingHoursEvent(_DAY, Decimal(10)))
    assert paid.period_gross - payslip(9).period_gross == Decimal("131.27")


@pytest.mark.parametrize(
    ("event", "indemnity"),
    [
        (
            DisabilityPermitEvent(
                days=(_DAY, _DAY + timedelta(1), _DAY + timedelta(2))
            ),
            "262.95",
        ),
        (
            DisabilityPermitEvent(days=(), hours=(LeaveHours(_DAY, Decimal(2)),)),
            "26.25",
        ),
    ],
    ids=["three_days", "two_hours"],
)
def test_the_permits_for_a_disability(
    event: DisabilityPermitEvent, indemnity: str
) -> None:
    """P. 129 c. 10: 3 x 2278.83 / 26, or 2 x 2218.50 / 169, paid whole."""
    paid = payslip(9, None, event)
    assert paid.unpaid_absence_deduction == Decimal(indemnity)
    assert paid.paid_gross == Decimal("2278.83")
