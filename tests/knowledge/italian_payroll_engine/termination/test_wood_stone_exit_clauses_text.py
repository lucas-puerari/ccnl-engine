"""2014 signed CCNL arts. 86, 87 and 90, PDF pp. 69-71."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def test_wood_office_notice_recipient_can_end_notice_without_indemnity() -> None:
    """The employer attests it stopped the received notice: zero, not EUR 1776.35."""
    worker = Leaver(
        _ID, "D", date(2026, 1, 1), WorkerCategory.IMPIEGATO, subsector="legno"
    )
    ended = terminate(
        worker, date(2026, 3, 10), TerminationCause.RESIGNATION, early_end=True
    )
    normal = terminate(worker, date(2026, 3, 10), TerminationCause.RESIGNATION)
    assert decision(ended, "notice_not_owed").amount == Decimal(0)
    assert decision(normal, "notice_withheld_from_worker").amount == Decimal("1776.35")


@pytest.mark.parametrize(
    ("subsector", "withheld"),
    [("lapidei", "1861.94"), ("lapidei_pmi", "1873.85")],  # minimum x 13/12
)
def test_stone_office_notice_has_no_wood_waiver(subsector: str, withheld: str) -> None:
    """Art. 99 of 2024 (p. 6) has no waiver: an issue, not EUR 0; the band stays."""
    worker = Leaver(
        _ID, "5", date(2026, 1, 1), WorkerCategory.IMPIEGATO, subsector=subsector
    )
    ended = terminate(
        worker, date(2026, 3, 10), TerminationCause.RESIGNATION, early_end=True
    )
    normal = terminate(worker, date(2026, 3, 10), TerminationCause.RESIGNATION)
    assert "notice_early_end_rule_missing" in {i.code for i in ended.issues}
    assert not [d for d in ended.decisions if d.reason_code == "notice_not_owed"]
    assert decision(normal, "notice_withheld_from_worker").amount == Decimal(withheld)


def test_manual_dismissal_for_just_cause_has_no_notice_indemnity() -> None:
    """The employer attests serious misconduct: zero instead of EUR 1776.35."""
    worker = Leaver(
        _ID, "D", date(2026, 1, 1), WorkerCategory.OPERAIO, subsector="legno"
    )
    for_cause = terminate(worker, date(2026, 3, 10), just_cause=True)
    ordinary = terminate(worker, date(2026, 3, 10))
    assert decision(for_cause, "notice_not_owed").amount == Decimal(0)
    assert decision(ordinary, "notice_indemnity_due").amount == Decimal("1776.35")


def test_stone_dismissal_for_just_cause_has_no_notice_indemnity() -> None:
    """The employer attests serious misconduct: zero instead of EUR 1861.94."""
    worker = Leaver(
        _ID, "5", date(2026, 1, 1), WorkerCategory.OPERAIO, subsector="lapidei"
    )
    for_cause = terminate(worker, date(2026, 3, 10), just_cause=True)
    ordinary = terminate(worker, date(2026, 3, 10))
    assert decision(for_cause, "notice_not_owed").amount == Decimal(0)
    assert decision(ordinary, "notice_indemnity_due").amount == Decimal("1861.94")


def test_wood_paid_notice_does_not_extend_tfr_service() -> None:
    """The April indemnity does not add April to the March TFR service."""
    worker = Leaver(
        _ID, "D", date(2026, 1, 1), WorkerCategory.IMPIEGATO, subsector="legno"
    )
    result = terminate(worker, date(2026, 3, 31))
    due = decision(result, "notice_indemnity_due")
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    assert due.amount == Decimal("1776.35")
    assert due.inputs["notice_last_day"] == "2026-04-30"
    assert tfr.inputs["quota"] == Decimal("163.92")


def test_earned_variable_pay_enters_office_tfr() -> None:
    """An employer-attested EUR 135 earned order adds EUR 135 / 13.5 = EUR 10."""

    def quota(earned: bool) -> Decimal:
        """Return the monthly gross TFR provision for the attested pay.

        Returns:
            The TFR quota before the IVS deduction.
        """
        run = commercio_run(
            ccnl_id=_ID,
            level_code="D",
            category=WorkerCategory.IMPIEGATO,
            employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            individual_elements=(
                (IndividualElement(code="earned_order", monthly=Decimal(135)),)
                if earned
                else ()
            ),
        )
        (tfr,) = (d for d in run.decisions if d.capability == "tfr")
        return Decimal(tfr.inputs["quota"])

    assert quota(False) == Decimal("121.46")
    assert quota(True) == Decimal("131.46")
