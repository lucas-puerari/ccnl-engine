"""The choice of the payer and the pay a day of leave loses in each base."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.public import services
from italian_payroll_engine.absence.insured.public.handlers import by_payer
from italian_payroll_engine.absence.insured.public.rules import PublicPay, PublicPayer
from italian_payroll_engine.absence.insured.public.services import post_public_leave
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.event.handlers import EventEffect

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
