"""The compulsory paternity leave, paid on the pay of the month before.

Metalmeccanico Federmeccanica C3 impiegato, 2158.26 EUR a month, daily
quota by 26.  Ten working days of leave, 2-6 and 9-13 March 2026; February
paid 2400.00 with 13 monthly payments a year.  By hand (art. 29 and art. 23
D.Lgs. 151/2001): RMGG (2400 + 2400 / 12) / 30 = 86.666667; INPS indemnity
100% * 86.666667 * 10 = 866.67; deduction 2158.26 * 10 / 26 = 830.10.  On
the pay of the run the indemnity would be 779.37.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.paternity.handlers import (
    _handle_paternity_leave,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import InpsSicknessBase, PaternityLeaveEvent
from italian_payroll_engine.inputs import FixedTerm, WorkerCategory
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


def test_paternity_without_daily_quota_cannot_post() -> None:
    """The CCNL quota is needed to deduct paternity pay; its absence blocks posting."""
    effect = _handle_paternity_leave(
        PaternityLeaveEvent((date(2026, 3, 2),)),
        event_context(_req(3), daily_quota=False),
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "paternity_leave",
        True,
    )


@pytest.mark.parametrize(
    ("days", "match"),
    [
        ((), "1 to 25 days"),
        (tuple(date(2026, 3, d) for d in range(1, 27)), "1 to 25 days"),
        ((date(2026, 3, 3), date(2026, 3, 2)), "in order, each day once"),
        ((date(2026, 3, 2), date(2026, 3, 2)), "in order, each day once"),
    ],
)
def test_the_days_are_one_to_twenty_five_in_order(
    days: tuple[date, ...], match: str
) -> None:
    """Art. 27-bis: ten working days, twenty for a multiple birth, and more.

    A CCNL may add a few days at the employer's charge.
    """
    with pytest.raises(InvalidInputError, match=match):
        PaternityLeaveEvent(days)


def test_paternity_posts_the_daily_deduction_and_prior_pay_indemnity() -> None:
    """One C3 day deducts 2158.26 / 26 and advances 2400 * 13 / 12 / 30."""
    leave = PaternityLeaveEvent(
        (date(2026, 3, 2),), InpsSicknessBase(Decimal(2400), Decimal(0))
    )
    ctx = event_context(_req(3, leave, category=WorkerCategory.IMPIEGATO))

    effect = _handle_paternity_leave(leave, ctx)

    assert {item.item_id: (item.kind, item.amount) for item in effect.items} == {
        "evt0_abs": ("absence_deduction", Decimal("83.01")),
        "evt0_inps": ("maternity_item", Decimal("86.67")),
    }


def test_paternity_posts_the_extra_contract_day_as_employer_pay() -> None:
    """Uniontessile art. 58 adds day eleven; level 1 pays 1558 / 26 = 59.92."""
    leave = PaternityLeaveEvent((date(2026, 1, 26),), days_taken_before=10)
    ctx = event_context(_req(1, leave, slug="tessile-pmi-uniontessile", level="1"))

    effect = _handle_paternity_leave(leave, ctx)

    assert {item.item_id: (item.kind, item.amount) for item in effect.items} == {
        "evt0_ownabs": ("absence_deduction", Decimal("59.92")),
        "evt0_own": ("absence_integration_item", Decimal("59.92")),
    }


@pytest.mark.parametrize(
    ("patron", "top_up"), [(None, None), ("03-19", Decimal("9.63"))]
)
def test_paternity_tops_up_only_the_stated_local_holiday(
    patron: str | None, top_up: Decimal | None
) -> None:
    """Studi art. 110: 1706.37 / 26 = 65.63, less INPS 1440 * 14 / 12 / 30 = 56."""
    leave = PaternityLeaveEvent(
        (date(2026, 3, 19),), InpsSicknessBase(Decimal(1440), Decimal(0))
    )
    request = _req(
        3,
        leave,
        slug="studi-professionali-confprofessioni",
        level="3",
        category=WorkerCategory.IMPIEGATO,
    )
    ctx = event_context(
        replace(request, employer=replace(request.employer, patron_saint_day=patron))
    )

    effect = _handle_paternity_leave(leave, ctx)

    integrations = {
        item.item_id: item.amount
        for item in effect.items
        if item.kind == "absence_integration_item"
    }
    assert integrations == ({} if top_up is None else {"evt0_intg": top_up})


def test_paternity_adds_what_inps_leaves_out_of_the_whole_pay() -> None:
    """Telecom art. 38: 1988.73 / 26 = 76.49, less INPS 1988.73 * 13 / 12 / 30."""
    leave = PaternityLeaveEvent(
        (date(2026, 3, 2),), InpsSicknessBase(Decimal("1988.73"), Decimal(0))
    )
    request = _req(3, leave, slug="telecomunicazioni-asstel", level="C1")

    effect = _handle_paternity_leave(leave, event_context(request))

    assert {item.item_id: (item.kind, item.amount) for item in effect.items} == {
        "evt0_abs": ("absence_deduction", Decimal("76.49")),
        "evt0_inps": ("maternity_item", Decimal("71.82")),
        "evt0_intg": ("absence_integration_item", Decimal("4.67")),
    }


def test_paternity_records_a_final_decision_for_modelled_leave() -> None:
    """Compulsory paternity is modelled even without a contract top-up."""
    leave = PaternityLeaveEvent(
        (date(2026, 3, 2),), InpsSicknessBase(Decimal(2400), Decimal(0))
    )
    ctx = event_context(_req(3, leave, category=WorkerCategory.IMPIEGATO))

    (decision,) = _handle_paternity_leave(leave, ctx).decisions

    assert decision.status is CalculationStatus.FINAL


def test_paternity_records_insurer_cover_for_an_inps_advance() -> None:
    """An advance by the employer does not make the employer the payer."""
    leave = PaternityLeaveEvent(
        (date(2026, 3, 2),), InpsSicknessBase(Decimal(2400), Decimal(0))
    )
    ctx = event_context(_req(3, leave, category=WorkerCategory.IMPIEGATO))

    assert _handle_paternity_leave(leave, ctx).cover is DayCover.INSURER


def test_paternity_identifies_the_missing_prior_pay_fact() -> None:
    """A computable but unstated prior base is a provisional paternity fact."""
    leave = PaternityLeaveEvent((date(2026, 3, 2),))
    ctx = event_context(_req(3, leave, category=WorkerCategory.IMPIEGATO))

    (issue,) = _handle_paternity_leave(leave, ctx).issues

    assert (issue.code, issue.capability, issue.fact, issue.status) == (
        "paternity_base_pay_unknown",
        "paternity_leave",
        "paternity_base_pay",
        CalculationStatus.PROVISIONAL,
    )


def test_paternity_attributes_the_unresolved_seasonal_payer() -> None:
    """Without a known seasonal clause, the advance is provisional but not blocked."""
    leave = PaternityLeaveEvent(
        (date(2026, 3, 2),), InpsSicknessBase(Decimal(2400), Decimal(0))
    )
    request = _req(3, leave, category=WorkerCategory.IMPIEGATO)
    ctx = event_context(replace(request, contract_type=FixedTerm(peak_period=True)))

    (issue,) = _handle_paternity_leave(leave, ctx).issues

    assert (issue.code, issue.capability, issue.blocks) == (
        "inps_seasonal_payer_unknown",
        "paternity_leave",
        False,
    )


def test_paternity_rejection_outside_the_run_identifies_the_feature() -> None:
    """A leave entirely in April must not post in March."""
    leave = PaternityLeaveEvent((date(2026, 4, 1),))
    ctx = event_context(_req(3))

    with pytest.raises(InvalidInputError) as rejected:
        _handle_paternity_leave(leave, ctx)

    assert (rejected.value.field, rejected.value.feature) == (
        "PaternityLeaveEvent",
        "paternity_leave",
    )
