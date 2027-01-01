"""The choice of the payer and the pay a day of leave loses in each base."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.public import services
from italian_payroll_engine.absence.insured.public.handlers import by_payer
from italian_payroll_engine.absence.insured.public.rules import PublicPay, PublicPayer
from italian_payroll_engine.absence.insured.public.services import post_public_leave
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    context,
    no_hourly_base,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))


@pytest.mark.parametrize(
    ("terms", "handled_by"),
    [
        (None, "private"),
        (SimpleNamespace(public=None), "private"),
        (SimpleNamespace(public=PublicPayer()), "public"),
    ],
    ids=["no-terms", "private-employer", "administration"],
)
def test_the_employer_chooses_the_handler(
    terms: SimpleNamespace | None, handled_by: str
) -> None:
    """INPS is the payer unless the run is of a public administration."""
    effects = {"private": EventEffect(), "public": EventEffect()}
    handle = by_payer(
        lambda _event, _ctx: effects["private"],
        lambda _event, _ctx, _terms, _payer: effects["public"],
    )

    found = handle(object(), cast("_EventHandlerCtx", SimpleNamespace(insured=terms)))

    assert found is effects[handled_by]


@pytest.mark.parametrize(
    ("deduction", "paid", "cover"),
    [
        (100, 100, "employer"),
        (100, 30, "employer"),
        (0, 0, "employer"),
        (100, 0, "nobody"),
    ],
    ids=["whole", "reduced", "hours-paid-whole", "unpaid"],
)
def test_no_insurer_pays_the_days_of_a_public_leave(
    deduction: int, paid: int, cover: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The administration pays them, or nobody: the month keeps its minimum."""
    monkeypatch.setattr(services, "post_lines", lambda _lines, _ctx: EventEffect())
    terms = SimpleNamespace(
        pay=None, public=None, rule="insured_absence", rule_version="2026.1"
    )

    effect = post_public_leave(
        "parental_leave",
        PublicPay(Decimal(1), Decimal(deduction), Decimal(paid), Decimal(1)),
        (_WEEK[0], _WEEK[0]),
        None,
        cast("InsuredTerms", terms),
        cast("_EventHandlerCtx", None),
    )

    assert effect.cover is DayCover(cover)


@pytest.mark.parametrize("unpaid_days", [0, 1, 3])
def test_school_rpd_leaves_tfr_only_in_proportion_to_unpaid_days(
    unpaid_days: int,
) -> None:
    """The TFR-only RPD loses 1/30 for each unpaid day."""
    ctx = context("istruzione-ricerca-aran", "DOCENTE_SECONDARIA")
    terms = present(ctx.insured)
    # Istruzione 2022-24 salary tables: 2105.59 of common pay and A3's 205.10 RPD.
    # Three days are deducted and all but the unpaid portion are paid back.
    rpd = Decimal("205.10")
    salary = Decimal("2105.59") + rpd
    deduction = (salary * 3 / 30).quantize(Decimal("0.01"), ROUND_HALF_UP)
    lost = (salary * unpaid_days / 30).quantize(Decimal("0.01"), ROUND_HALF_UP)
    effect = post_public_leave(
        "parental_leave",
        PublicPay(
            Decimal(3),
            deduction,
            deduction - lost,
            Decimal(3),
            outside_tfs=lost,
            figurative=lost,
        ),
        (_WEEK[0], _WEEK[2]),
        None,
        terms,
        ctx,
    )

    expected_rpd = (rpd * unpaid_days / 30).quantize(Decimal("0.01"), ROUND_HALF_UP)
    assert effect.tfr_only_lost == expected_rpd
    assert effect.tfr_delta == -lost
    assert effect.figurative_pay == lost
    assert [item.amount for item in effect.items] == (
        [deduction] if unpaid_days == 3 else [deduction, deduction - lost]
    )
    issues = [(issue.code, issue.blocks) for issue in effect.issues]
    assert issues == ([("public_leave_day_unsettled", False)] if unpaid_days else [])
    assert [item.item_id for item in effect.items] == (
        ["evt0_abs"] if unpaid_days == 3 else ["evt0_abs", "evt0_own"]
    )
    if unpaid_days:
        assert "deducted by by_30" in effect.issues[0].message
        assert effect.issues[0].capability == "parental_leave"


@pytest.mark.parametrize(
    (
        "capability",
        "deduction",
        "paid",
        "figurative",
        "unpriced",
        "whole",
        "status",
        "reason",
        "amounts",
    ),
    [
        (
            "parental_leave",
            100,
            30,
            70,
            0,
            False,
            CalculationStatus.FINAL,
            "public_employer_pays",
            {"deduction": 100, "paid": 30, "figurative_pay": 70},
        ),
        (
            "nursing_rests",
            100,
            100,
            0,
            0,
            True,
            CalculationStatus.FINAL,
            "public_employer_pays",
            {"deduction": 100, "paid": 100, "figurative_pay": 0},
        ),
        (
            "nursing_rests",
            0,
            0,
            0,
            2,
            True,
            CalculationStatus.FINAL,
            "public_leave_hours_paid_whole",
            {"hours_not_priced": 2},
        ),
        (
            "disability_permits",
            100,
            50,
            0,
            2,
            False,
            CalculationStatus.INCOMPLETE,
            "public_leave_hours_unpriced",
            {"deduction": 100, "paid": 50, "figurative_pay": 0, "hours_not_priced": 2},
        ),
    ],
    ids=[
        "reduced-pay",
        "priced-whole-hours",
        "unpriced-whole-hours",
        "day-and-unpriced-hours",
    ],
)
def test_decision_reports_only_the_portion_that_can_be_priced(
    capability: str,
    deduction: int,
    paid: int,
    figurative: int,
    unpriced: int,
    whole: bool,
    status: CalculationStatus,
    reason: str,
    amounts: dict[str, int],
) -> None:
    """Unpriced hours never have amounts; known day amounts survive alongside them."""
    ctx = no_hourly_base() if unpriced else context()
    pay = PublicPay(
        Decimal(2 if whole else 1),
        Decimal(deduction),
        Decimal(paid),
        Decimal(1),
        figurative=Decimal(figurative),
        unpriced=Decimal(unpriced),
        unpriced_whole=whole,
    )

    effect = post_public_leave(
        capability, pay, (_WEEK[0], _WEEK[1]), None, present(ctx.insured), ctx
    )

    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code) == (status, reason)
    assert decision.amount == (None if unpriced else Decimal(paid))
    assert decision.inputs == {
        "first_day": "2026-03-02",
        "last_day": "2026-03-03",
        **{key: Decimal(value) for key, value in amounts.items()},
    }


@pytest.mark.parametrize(
    ("capability", "paid", "outside_tfs", "figurative"),
    [("parental_leave", 30, 0, 70), ("extraordinary_leave", 100, 100, 0)],
    ids=["cash-loss-only", "tfs-loss-only"],
)
def test_unsettled_day_quota_matters_to_either_cash_or_tfs(
    capability: str, paid: int, outside_tfs: int, figurative: int
) -> None:
    """A cash or TFS loss alone is enough to need a quota notice."""
    ctx = context("istruzione-ricerca-aran", "DOCENTE_SECONDARIA")
    pay = PublicPay(
        Decimal(1),
        Decimal(100),
        Decimal(paid),
        Decimal(1),
        outside_tfs=Decimal(outside_tfs),
        figurative=Decimal(figurative),
    )

    effect = post_public_leave(
        capability, pay, (_WEEK[0], _WEEK[0]), None, present(ctx.insured), ctx
    )

    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.capability, issue.blocks) == (
        "public_leave_day_unsettled",
        CalculationStatus.PROVISIONAL,
        capability,
        False,
    )


@pytest.mark.parametrize(
    ("basis", "expected_loss"),
    [("complete", "80.00"), ("no-ccnl", "80.00"), ("no-month", "100.00")],
)
def test_only_allowances_in_the_absence_base_can_leave_tfr(
    basis: str, expected_loss: str
) -> None:
    """The deductible cash supplement is outside TFR; the RPD is outside the quota."""
    ctx = context("istruzione-ricerca-aran", "DOCENTE_SECONDARIA")
    terms = present(ctx.insured)
    month = present(terms.pay)
    rpd, rpd_value = next(
        (a, v) for a, v in month.chain.allowances if a.code == "RPD_0"
    )
    supplement = Allowance(
        code="cash_supplement",
        description="Cash supplement outside TFR",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(600)
                ),
            )
        ),
        tfr_relevant=False,
    )
    chain = MonthlyPayChain(
        Decimal(2400),
        Decimal(0),
        (
            (supplement, Decimal(600)),
            (rpd.model_copy(update={"absence_relevant": False}), rpd_value),
        ),
    )
    terms = replace(
        terms, pay=None if basis == "no-month" else replace(month, chain=chain)
    )
    ctx = replace(
        ctx, insured=terms, hourly=HourlyTerms() if basis == "no-ccnl" else ctx.hourly
    )
    # The priced leave took 100 off TFS. With a monthly breakdown, 600/3000 of
    # that loss was never in TFR and is not subtracted. The RPD was not deducted.
    pay = PublicPay(
        Decimal(1), Decimal(100), Decimal(100), Decimal(1), outside_tfs=Decimal(100)
    )

    effect = post_public_leave(
        "extraordinary_leave", pay, (_WEEK[0], _WEEK[0]), None, terms, ctx
    )

    assert effect.tfr_delta == -Decimal(expected_loss)
    assert effect.tfr_only_lost == Decimal(0)


def test_unread_clause_blocks_as_incomplete_without_posting() -> None:
    """Without its agreement's clause the administration cannot price this leave."""
    effect = services.clause_unread("parental_leave")

    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.capability, issue.cause, issue.blocks) == (
        "public_leave_clause_unread",
        CalculationStatus.INCOMPLETE,
        "parental_leave",
        IssueCause.RULE,
        True,
    )
