"""The quota una tantum a fund charges at the enrolment, in the month of hiring."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.decision.models import CalculationStatus, IssueCause
from ccnl_engine.employment.fact.inputs import WeeklyHours
from ccnl_engine.fund.health.enrolment.models import EnrolmentFee
from ccnl_engine.fund.health.enrolment.rules import (
    enrolment_fee,
    first_enrolment_notice,
)
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext

_HIRED = date(2026, 6, 10)


def _series(value: str, since: str = "2018-01-01") -> TimeSeries:
    return TimeSeries.model_validate({
        "periods": [{"valid_from": since, "valid_until": None, "value": value}]
    })


_FEE = EnrolmentFee(employer=_series("15"), part_time=_series("8"))


def _ctx(
    *,
    hired: date | None = _HIRED,
    competence: date = date(2026, 6, 1),
    kind: RunKind = RunKind.REGULAR,
    weekly: str | None = None,
    joined: frozenset[str] | None = None,
) -> RunContext:
    period = None if hired is None else SimpleNamespace(started_on=hired)
    hours = None if weekly is None else WeeklyHours(Decimal(weekly))
    request = SimpleNamespace(
        employment_period=period,
        weekly_hours=hours,
        funds_joined_before=joined,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    contract = SimpleNamespace(tctx=SimpleNamespace(competence=competence))
    return SimpleNamespace(request=request, contract=contract, run_kind=kind)  # type: ignore[return-value]


def _fund(fee: EnrolmentFee | None = _FEE, code: str = "quas") -> ContractualFund:
    return SimpleNamespace(enrolment_fee=fee, code=code)  # type: ignore[return-value]


@pytest.mark.parametrize(
    ("ctx", "fee"),
    [
        (_ctx(), Decimal(15)),
        (_ctx(weekly="20"), Decimal(8)),
        (_ctx(weekly="40"), Decimal(15)),
        (_ctx(competence=date(2026, 7, 1)), Decimal(0)),
        (_ctx(competence=date(2025, 6, 1)), Decimal(0)),
        (_ctx(kind=RunKind.THIRTEENTH), Decimal(0)),
        (_ctx(kind=RunKind.FOURTEENTH), Decimal(0)),
        (_ctx(hired=None), Decimal(0)),
    ],
    ids=[
        "hire-month",
        "part-time",
        "full-time-stated",
        "next-month",
        "same-month-other-year",
        "thirteenth",
        "fourteenth",
        "unknown-hire",
    ],
)
def test_the_fee_of_the_month_of_hiring(ctx: RunContext, fee: Decimal) -> None:
    """Charged once, in a run of the month of hiring, the part-time fee apart."""
    assert enrolment_fee(_fund(), ctx) == fee


def test_no_fee_without_a_clause() -> None:
    """A fund with no enrolment fee charges nothing."""
    assert enrolment_fee(_fund(None), _ctx()) == 0


def test_a_part_timer_pays_the_fee_of_all_when_none_is_set() -> None:
    """No part-time fee: the part-timer is charged the general one."""
    fee = EnrolmentFee(employer=_series("285.90"))
    assert enrolment_fee(_fund(fee), _ctx(weekly="20")) == Decimal("285.90")


def test_no_fee_before_the_clause() -> None:
    """Hired before the fee applied: nothing."""
    fee = EnrolmentFee(employer=_series("340", since="2027-01-01"))
    assert enrolment_fee(_fund(fee), _ctx()) == 0


_FIRST = EnrolmentFee(employer=_series("340"), first_only=True)


@pytest.mark.parametrize(
    ("fee", "joined", "due"),
    [
        (_FIRST, None, "340"),
        (_FIRST, frozenset(), "340"),
        (_FIRST, frozenset({"est"}), "340"),
        (_FIRST, frozenset({"quas"}), "0"),
        (_FEE, frozenset({"quas"}), "15"),
    ],
)
def test_a_first_enrolment_fee_is_owed_once_in_a_life(
    fee: EnrolmentFee, joined: frozenset[str] | None, due: str
) -> None:
    """A worker an earlier employer enrolled owes none, if the fee says so."""
    assert enrolment_fee(_fund(fee), _ctx(joined=joined)) == Decimal(due)


def test_the_unstated_enrolment_has_a_notice() -> None:
    """It names the funds that charge the fee, and does not stop the run."""
    funds = (_fund(_FIRST), _fund(_FIRST, "cadiprof"), _fund(_FEE, "est"), _fund(None))
    (notice,) = first_enrolment_notice(funds, _ctx())
    assert notice.code == "fund_first_enrolment_unknown"
    assert notice.message == (
        "the funds quas, cadiprof charge a fee at the first enrolment of the "
        "worker only: it is charged as if this were the first; state "
        "Employment.funds_joined_before"
    )
    assert notice.cause is IssueCause.FACT
    assert notice.status is CalculationStatus.PROVISIONAL
    assert (notice.fact, notice.capability) == (
        "funds_joined_before",
        "contractual_funds",
    )
    assert not notice.blocks


@pytest.mark.parametrize(
    ("fee", "ctx"),
    [
        (_FIRST, _ctx(joined=frozenset())),
        (_FIRST, _ctx(competence=date(2026, 7, 1))),
        (_FEE, _ctx()),
        (None, _ctx()),
    ],
    ids=["stated", "no-fee-in-the-month", "fee-of-every-hiring", "no-fee"],
)
def test_no_notice_when_nothing_is_guessed(
    fee: EnrolmentFee | None, ctx: RunContext
) -> None:
    """Only a fee charged on an unstated fact is told."""
    assert first_enrolment_notice((_fund(fee),), ctx) == ()
