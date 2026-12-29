"""The year of the enrolment in a yearly fund (QuAS regulation art. 3)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.fund.health.first_year.rules import (
    first_year_notice,
    first_year_shares,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

_LEVELS = frozenset({"A", "B"})
_QUAS = frozenset({"quas"})
_NOTHING = (Decimal(0), Decimal(0))
_WHOLE = (Decimal(1), Decimal(1))


def _ctx(
    hired: date | None,
    competence: date,
    *,
    promotion: tuple[date, str] | None = None,
    paid: frozenset[str] | None = None,
    pays: frozenset[str] = _QUAS,
    kind: RunKind = RunKind.REGULAR,
) -> RunContext:
    seniority = SimpleNamespace(promotion=None)
    if promotion is not None:
        day, level = promotion
        seniority.promotion = SimpleNamespace(effective_on=day, from_level=level)
    request = SimpleNamespace(
        employment_period=None if hired is None else SimpleNamespace(started_on=hired),
        seniority=seniority,
        funds_paid_this_year=paid,
        employer=SimpleNamespace(contractual_funds=pays),
    )
    contract = SimpleNamespace(tctx=SimpleNamespace(competence=competence))
    return SimpleNamespace(request=request, contract=contract, run_kind=kind)  # type: ignore[return-value]


def _fund(
    since: date | None = date(2025, 1, 1),
    levels: frozenset[str] | None = _LEVELS,
    code: str = "quas",
) -> ContractualFund:
    return SimpleNamespace(  # type: ignore[return-value]
        code=code,
        levels=levels,
        first_year_whole_from=since,
        alternative=object(),
        alternative_in=None,
        group=None,
    )


@pytest.mark.parametrize(
    ("hired", "months"),
    [
        (date(2026, 1, 1), 12),
        (date(2026, 1, 15), 12),
        (date(2026, 1, 16), 11),
        (date(2026, 11, 16), 1),
        (date(2026, 12, 15), 1),
        (date(2026, 12, 16), 0),
    ],
    ids=str,
)
def test_the_months_left_of_the_firm_and_the_whole_share(
    hired: date, months: int
) -> None:
    """The 15th is the last day that counts its month."""
    ctx = _ctx(hired, hired.replace(day=1))

    assert first_year_shares(_fund(), ctx) == (Decimal(months) / 12, Decimal(1))


@pytest.mark.parametrize(
    ("hired", "competence"),
    [
        (date(2026, 3, 10), date(2026, 4, 1)),
        (date(2026, 3, 10), date(2026, 12, 1)),
    ],
    ids=["next-month", "december"],
)
def test_nothing_more_in_the_year(hired: date, competence: date) -> None:
    """The other months of the first year charge nothing."""
    assert first_year_shares(_fund(), _ctx(hired, competence)) == _NOTHING


@pytest.mark.parametrize(
    ("since", "hired", "competence"),
    [
        (None, date(2026, 3, 10), date(2026, 3, 1)),
        (date(2025, 1, 1), None, date(2026, 3, 1)),
        (date(2025, 1, 1), date(2025, 3, 10), date(2026, 3, 1)),
        (date(2025, 1, 1), date(2024, 12, 31), date(2024, 12, 1)),
    ],
    ids=["no-rule", "unknown-hiring", "year-after", "before-the-rule"],
)
def test_the_other_years_are_charged_as_usual(
    since: date | None, hired: date | None, competence: date
) -> None:
    """No share of its own: the fund is charged a twelfth a month."""
    assert first_year_shares(_fund(since), _ctx(hired, competence)) is None


def test_the_first_day_of_the_rule() -> None:
    """An enrolment on the day the rule starts is under it."""
    day = date(2025, 1, 1)

    assert first_year_shares(_fund(day), _ctx(day, day)) == _WHOLE


@pytest.mark.parametrize(
    ("levels", "level", "shares"),
    [
        (_LEVELS, "1", (Decimal(8) / 12, Decimal(1))),
        (_LEVELS, "B", None),
        (None, "1", None),
    ],
    ids=["becomes-a-quadro", "was-a-quadro", "fund-of-every-level"],
)
def test_a_passage_from_a_level_out_of_the_fund(
    levels: frozenset[str] | None,
    level: str,
    shares: tuple[Decimal, Decimal] | None,
) -> None:
    """Hired in 2020, passed on 1 May 2026: enrolled in May, if new to it."""
    passage = (date(2026, 5, 1), level)
    ctx = _ctx(date(2020, 1, 1), date(2026, 5, 1), promotion=passage)

    assert first_year_shares(_fund(levels=levels), ctx) == shares


@pytest.mark.parametrize(
    ("paid", "shares"),
    [
        (_QUAS, _NOTHING),
        (frozenset({"est"}), (Decimal(10) / 12, Decimal(1))),
        (frozenset(), (Decimal(10) / 12, Decimal(1))),
    ],
    ids=["paid", "another-fund", "none"],
)
def test_a_year_paid_by_an_earlier_employer(
    paid: frozenset[str], shares: tuple[Decimal, Decimal]
) -> None:
    """Nothing is due for the year when the fund is named."""
    ctx = _ctx(date(2026, 3, 10), date(2026, 3, 1), paid=paid)

    assert first_year_shares(_fund(), ctx) == shares


def test_the_notice_of_a_year_charged_unasked() -> None:
    """It names the funds the employer pays and does not stop the run."""
    funds = (_fund(), _fund(code="other"), _fund(None, code="monthly"))
    pays = frozenset({"quas", "other", "monthly"})
    ctx = _ctx(date(2026, 1, 2), date(2026, 1, 1), pays=pays)

    (notice,) = first_year_notice(funds, ctx)

    assert notice.code == "fund_year_paid_before_unknown"
    assert notice.message == (
        "quas, other: the whole share of the worker for the year and the months "
        "left of the employer's are charged at the enrolment, as if no earlier "
        "employer had paid the year; the first employer of the year pays it and a "
        "later one owes nothing: state Employment.funds_paid_this_year"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.FACT
    assert notice.fact == "funds_paid_this_year"
    assert notice.capability == "contractual_funds"
    assert not notice.blocks


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(date(2026, 3, 10), date(2026, 3, 1), paid=frozenset()),
        _ctx(date(2026, 3, 10), date(2026, 3, 1), pays=frozenset()),
        _ctx(date(2026, 3, 10), date(2026, 3, 1), kind=RunKind.THIRTEENTH),
        _ctx(date(2026, 3, 10), date(2026, 3, 1), kind=RunKind.FOURTEENTH),
        _ctx(date(2026, 3, 10), date(2026, 4, 1)),
        _ctx(date(2026, 1, 1), date(2026, 1, 1)),
        _ctx(date(2025, 3, 10), date(2026, 3, 1)),
        _ctx(None, date(2026, 3, 1)),
        _ctx(date(2020, 1, 2), date(2026, 5, 1), promotion=(date(2026, 5, 1), "1")),
    ],
    ids=[
        "stated",
        "not-paid",
        "thirteenth",
        "fourteenth",
        "next-month",
        "hired-on-1-january",
        "year-after",
        "unknown-hiring",
        "passage",
    ],
)
def test_no_notice(ctx: RunContext) -> None:
    """Nothing charged, or nothing an earlier employer can have paid."""
    assert first_year_notice((_fund(),), ctx) == ()


def test_the_notice_of_a_hiring_on_1_february() -> None:
    """Only the 1 January leaves no room for an earlier employer."""
    ctx = _ctx(date(2026, 2, 1), date(2026, 2, 1))

    assert len(first_year_notice((_fund(),), ctx)) == 1
