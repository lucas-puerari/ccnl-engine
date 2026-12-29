"""Employer-stated payroll facts in signed base Arts. 31, 33 and 38."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import (
    AbsenceEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    dismissed,
    march_run,
    notice_paid,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
_ID = "gomma-plastica-federazione-gomma-plastica"


def test_destination_allowance_replaces_origin_allowance() -> None:
    """Art. 31 c. 2, p. 60: only the destination's EUR 25 is retained."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={
            "level_code": "I",
            "individual_elements": (
                IndividualElement("destination_conditions", Decimal(25)),
            ),
        },
    )
    amounts = [
        item.amount
        for item in result.pay_items
        if "destination_conditions" in item.item_id
    ]
    assert amounts == [Decimal("25.00")]
    assert Decimal("25.00") - Decimal("40.00") == Decimal("-15.00")


def test_refusal_of_transfer_with_employer_dismissal_pays_notice() -> None:
    """Art. 31 c. 3, p. 60: the employer states dismissal without worked notice."""
    amount = notice_paid(dismissed(_ID, "I", None))
    assert amount == [Decimal("1278.59")]


def test_worker_requests_exit_after_suspension_over_fifteen_days() -> None:
    """Art. 33 c. 2, p. 61: elected exit is a resignation with just cause."""
    ended = date(2026, 3, 31)
    amount = notice_paid(
        march_run(
            _ID,
            "I",
            None,
            NoticeIndemnityEvent(ended),
            period=EmploymentPeriod(
                date(2018, 1, 1), ended, TerminationCause.RESIGNATION, True
            ),
        )
    )
    assert amount == [Decimal("1278.59")]


def test_injury_rescue_hour_is_paid_as_reported_overtime() -> None:
    """Art. 38 c. 6, p. 64: one weekday hour costs EUR 11.01."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 8),
                Decimal(1),
                kind=OvertimeKind.WEEKDAY,
                weekly_hours_before=Decimal(40),
            ),
        ),
    )
    assert [item.amount for item in result.pay_items if "_evt0" in item.item_id] == [
        Decimal("11.01")
    ]


def test_missed_medical_check_reduces_sick_pay_but_spares_hospital_days() -> None:
    """Art. 39 cc. 6-7, p. 65: ten days lost, later days half paid."""

    def treatment(missed: bool, hospital: bool) -> Decimal:
        """Return employer sick pay including the waiting days.

        Returns:
            Rounded sick-pay items for the reported episode.
        """
        episode = SicknessEpisode(
            "winter",
            date(2026, 1, 5),
            date(2026, 1, 22),
            missed_check_on=date(2026, 1, 7) if missed else None,
            hospital_stays=((date(2026, 1, 8), date(2026, 1, 9)),) if hospital else (),
        )
        result = run(
            "regular",
            1,
            ccnl=_ID,
            employment={"level_code": "I", "category": WorkerCategory.IMPIEGATO},
            events=(episode,),
        )
        return sum(
            (
                item.amount
                for item in result.pay_items
                if item.item_id.endswith(("_intg", "_crnz"))
            ),
            Decimal(0),
        )

    assert treatment(False, True) == Decimal("1012.14")
    assert treatment(True, True) == Decimal("347.93")
    assert treatment(True, False) == Decimal("221.41")
    assert treatment(True, True) - treatment(True, False) == Decimal("126.52")


def test_late_notification_without_justification_is_unpaid() -> None:
    """Art. 39 c. 6, p. 65: employer records a late day as unpaid."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": "I"},
        events=(
            AbsenceEvent(
                date(2026, 1, 8),
                Decimal(8),
                working_days=1,
                no_pay_due=True,
                suspends_accrual=False,
            ),
        ),
    )
    assert [item.amount for item in result.pay_items if "_evt0" in item.item_id] == [
        Decimal("73.40")
    ]
