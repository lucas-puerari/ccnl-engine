"""Hand-calculated payroll cases for signed Arts. 16, 22 and 23, pp. 42-51."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import (
    BonusEvent,
    LeaveTakenEvent,
    PieceworkEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import IndividualElement
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
run = partial(
    _run,
    9,
    ccnl="gomma-plastica-federazione-gomma-plastica",
    level="I",
    hired=date(2026, 1, 1),
    company_premium=True,
)
DAY = date(2026, 9, 15)


def test_certified_illness_interrupts_only_qualified_leave_days() -> None:
    """The employer certifies the admission or a prognosis exceeding eight days.

    Of five planned working days, two hospital days are not ferie. Keeping
    three rather than five days preserves two days at 1614.73 / 21.625.
    """
    planned = run(LeaveTakenEvent(DAY, LeaveBucket.FERIE, Decimal(5)))
    certified = run(LeaveTakenEvent(DAY, LeaveBucket.FERIE, Decimal(3)))
    planned_days = sum(
        (
            b.residual_twelfths
            for b in planned.closing_state.accrual.leave.balances
            if b.bucket is LeaveBucket.FERIE
        ),
        Decimal(0),
    )
    certified_days = sum(
        (
            b.residual_twelfths
            for b in certified.closing_state.accrual.leave.balances
            if b.bucket is LeaveBucket.FERIE
        ),
        Decimal(0),
    )
    assert (certified_days - planned_days) / 12 == Decimal(2)


def test_approved_extra_leave_cash_is_a_stated_one_off() -> None:
    """Art. 16 c. 8: justified impediment and days beyond four weeks are stated.

    One day at 1614.73 / 21.625 rounds to EUR 74.67. The employer must
    establish that the day may be paid without ending the employment. The
    closed list of art. 57 has no leave paid in cash: outside the TFR.
    """
    before = run()
    after = run(BonusEvent(DAY, Decimal("74.67"), tfr_relevant=False))
    # Only the 0.50% of L. 297/1982 on the contribution base: 74.67 x 0.50%.
    assert tfr_quota(after) - tfr_quota(before) == Decimal("-0.37")
    assert after.period_gross - before.period_gross == Decimal("74.67")


def test_recall_from_ferie_pays_both_travel_days() -> None:
    """Art. 16 c. 10: 30% of Art. 19 pay / 25 on each of two trips."""
    before = run()
    after = run(TravelAllowanceEvent(DAY, 2, True, "none", hours_away=Decimal(24)))
    assert after.period_gross - before.period_gross == Decimal("38.76")


def test_delegates_keep_normal_pay_during_tariff_discussion() -> None:
    """Art. 22 cc. 13-14: an approved working-time meeting is not unpaid.

    The employer states the approved meeting; no absence deduction is filed.
    At I the EUR 1,614.73 monthly minimum is retained.
    """
    meeting = run(elements=(IndividualElement("merito", Decimal(20)),))
    assert meeting.period_gross == Decimal("1634.73")


def test_employer_stated_transient_tariff_shortfall_is_paid() -> None:
    """Art. 22 c. 20: the company verifies the transient loss and its amount."""
    before = run(PieceworkEvent(DAY, Decimal(40), Decimal(40)))
    after = run(
        PieceworkEvent(DAY, Decimal(40), Decimal(40)),
        BonusEvent(DAY, Decimal(10), kind="commission"),
    )
    assert after.period_gross - before.period_gross == Decimal(10)


def test_interruptions_and_unsettled_tariffs_do_not_offset_guarantees() -> None:
    """Art. 22 cc. 25-26: two interrupted hours excluded, tariffs separated.

    Art. 17 p. 44 and Art. 22 pp. 47, 50: I's final share is
    0.08 x (1419.80 - 25.57) / 1444.57 = 0.077212180787.
    One 40-hour floor is (1614.73 + 6.50) x that share x 40/173 = 28.94.
    The EUR 50 on the first tariff cannot consume the second's 28.94.
    """
    events = (
        PieceworkEvent(DAY, Decimal(40), Decimal(50), "settling", Decimal("0.50")),
        PieceworkEvent(DAY, Decimal(40), Decimal(0), "settling", Decimal("0.50")),
    )
    assert paid(run(*events), "_piecework_minimum") == Decimal("28.94")


def test_long_job_advance_and_exit_settlement_do_not_double_pay() -> None:
    """Art. 22 cc. 27-29: 90% of estimated EUR 100, then EUR 120 final.

    Employer states the estimated profit and the completed job's final
    profit. A qualified unchanged switch to time work retains its profit.
    """
    advance = run(PieceworkEvent(DAY, Decimal(40), Decimal(90)))
    final = run(
        PieceworkEvent(DAY, Decimal(40), Decimal(120), already_paid=Decimal(90))
    )
    retained = run(PieceworkEvent(DAY, Decimal(40), Decimal(30)))
    assert paid(advance, "_piecework") == Decimal(90)
    assert paid(final, "_piecework") == Decimal(30)
    assert paid(retained, "_piecework") == Decimal(30)


def test_merit_and_biennial_increment_cannot_absorb_one_another() -> None:
    """Art. 23 c. 6: EUR 20 merit remains alongside EUR 10.33 scatto."""
    plain = run(hired=date(2023, 1, 1))
    merit = run(
        elements=(IndividualElement("merito", Decimal(20)),),
        hired=date(2023, 1, 1),
    )
    assert merit.period_gross - plain.period_gross == Decimal(20)
    assert sum(
        (i.amount for i in merit.pay_items if i.item_id.startswith("seniority")),
        Decimal(0),
    ) == Decimal("10.33")
