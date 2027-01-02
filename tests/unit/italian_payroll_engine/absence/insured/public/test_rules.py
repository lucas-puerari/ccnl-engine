"""What each day of a leave keeps when a public administration pays it."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from fractions import Fraction
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.extraordinary.models import (
    ExtraordinaryLeaveRates,
)
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.rules import (
    PublicPayer,
    day_units,
    excluded_part,
    extraordinary_share,
    paid_back,
    paid_share,
    parental_shares,
    part_shares,
    public_payer,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    clause,
    excluding,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.period.context.services import RunContext

_DAYS = tuple(date(2026, 3, day) for day in range(2, 6))
_ONE = Decimal(1)
_LAW = Decimal("0.80")


@pytest.mark.parametrize(
    ("before", "shares"),
    [
        (0, (1, 1, 1, 1)),
        (27, (1, 1, 1, _LAW)),
        (29, (1, _LAW, _LAW, _LAW)),
        (30, (_LAW,) * 4),
        (45, (_LAW,) * 4),
    ],
)
def test_the_first_days_take_the_place_of_the_statutory_ones(
    before: int, shares: tuple[Decimal | int, ...]
) -> None:
    """The days left of the thirty come first, whatever the law gives them."""
    rates = dict.fromkeys(_DAYS, _LAW)

    found = parental_shares(rates, clause(PublicLeave.PARENTAL, max_days=30), before)

    assert tuple(found.values()) == shares


def test_a_day_past_the_indemnified_months_has_no_pay() -> None:
    """The law gives no share: the day keeps nothing after the thirty."""
    rates = {_DAYS[0]: None, _DAYS[1]: None}

    found = parental_shares(rates, clause(PublicLeave.PARENTAL, max_days=30), 29)

    assert found == {_DAYS[0]: 1, _DAYS[1]: 0}


def test_half_days_are_weighted_by_their_parts() -> None:
    """A quarter of a day is left of the thirty: half of each first half day."""
    half = Fraction(1, 2)
    pieces = {
        _DAYS[0]: ((half, _LAW),),
        _DAYS[1]: ((Fraction(1, 4), _LAW), (Fraction(1, 4), None)),
    }
    rule = clause(PublicLeave.PARENTAL, max_days=30)

    found = part_shares(pieces, rule, Decimal("29.75"))

    assert found == {_DAYS[0]: Decimal("0.9"), _DAYS[1]: Decimal("0.4")}
    assert part_shares(pieces, rule, Decimal(31))[_DAYS[0]] == _LAW
    reduced = rule.model_copy(update={"share": Decimal("0.6")})
    assert part_shares(pieces, reduced, Decimal("29.75")) == {
        _DAYS[0]: Decimal("0.7"),
        _DAYS[1]: Decimal("0.4"),
    }


def test_a_clause_without_a_day_budget_keeps_the_statutory_rates() -> None:
    """Without a first-days budget no parental days or hours get overridden."""
    no_budget = clause(PublicLeave.MATERNITY)
    day = _DAYS[0]
    assert parental_shares({day: _LAW}, no_budget, 0) == {day: _LAW}
    assert part_shares({day: ((Fraction(1, 2), _LAW),)}, no_budget, Decimal(0)) == {
        day: _LAW
    }


@pytest.mark.parametrize(
    ("units", "paid"),
    [
        ((1, 1), "90.00"),
        # Only the second day is payable: all of the deduction is its own.
        ((0, 1), "80.00"),
        ((3, 1), "95.00"),
        ((0, 0), "0"),
    ],
)
def test_the_pay_is_in_proportion_to_the_units(
    units: tuple[int, int], paid: str
) -> None:
    """100.00 for two days, the first paid whole and the second at 80%."""
    shares = {_DAYS[0]: _ONE, _DAYS[1]: _LAW}
    of_day = {day: Decimal(u) for day, u in zip(_DAYS, units, strict=False)}

    assert paid_back(Decimal(100), shares, of_day) == Decimal(paid)


def _month(monthly: str, extra: int = 1) -> MonthPay:
    zero = Decimal(0)
    return MonthPay(
        MonthlyPayChain(Decimal(monthly), zero, ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        extra,
        zero,
    )


@pytest.mark.parametrize(
    ("last_pay", "rate", "year", "share", "known"),
    [
        # 1,200 x 13/12 over 1,000.
        ("1200", "0.2380", 2026, "1.3", True),
        # 57,836.96 / 1.238 / 12 = 3,893.17 and / 1.242 / 12 = 3,880.63.
        ("9000", "0.2380", 2026, "3.8931718", True),
        ("9000", "0.2420", 2026, "3.8806334", True),
        ("9000", "0.2380", 2099, "9.75", False),
    ],
    ids=["last-pay", "cpdel", "ctps", "year-without-ceiling"],
)
def test_the_extraordinary_leave_within_the_ceiling(
    last_pay: str, rate: str, year: int, share: str, *, known: bool
) -> None:
    """The ceiling is less the contributions of the administration."""
    rates = load_insured_absence_rates().extraordinary_leave
    payer = PublicPayer(pension_rate=Decimal(rate))

    found = extraordinary_share(Decimal(last_pay), _month("1000"), payer, rates, year)

    assert (round(found[0], 7), found[1]) == (Decimal(share), known)


def test_payable_units_are_not_the_value_of_the_days() -> None:
    """One weekday costs EUR 100, but still counts as just one unit."""
    sunday = date(2026, 3, 8)
    assert day_units(_month("2600"), (_DAYS[0], sunday)) == {
        _DAYS[0]: Decimal(1),
        sunday: Decimal(0),
    }


@pytest.mark.parametrize("with_rules", [True, False])
def test_public_payer_keeps_the_clauses_and_pension_rate(*, with_rules: bool) -> None:
    """The known 23.8% rate is not lost and an absent daily rule stays unsettled."""
    ccnl = load_ccnl("sanita-aran")
    rules = present(present(ccnl.work_rules).insured_absence)
    if not with_rules:
        ccnl = ccnl.model_copy(update={"work_rules": None})
    inps = SimpleNamespace(employer_rate=Decimal("0.238")) if with_rules else None
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=ccnl,
                year_rules=SimpleNamespace(inps=inps),
            )
        ),
    )
    payer = present(public_payer(ctx))
    assert payer.clauses == (rules.employer_paid if with_rules else ())
    assert payer.pension_rate == Decimal("0.238" if with_rules else "0")
    assert payer.day_unsettled is (not with_rules)


def test_the_ceiling_of_2012_is_the_one_inps_published() -> None:
    """INPS circ. 28/2012: 45,472.00 is 3,060.85 a month to the CPDEL."""
    data = load_insured_absence_rates().extraordinary_leave.model_dump()
    data["yearly_totals"] = [{"year": 2012, "amount": "45472.00"}]
    rates = ExtraordinaryLeaveRates.model_validate(data)
    payer = PublicPayer(pension_rate=Decimal("0.2380"))

    share, _ = extraordinary_share(Decimal(9000), _month("1"), payer, rates, 2012)

    assert round(share, 2) == Decimal("3060.85")


def test_the_clause_of_a_leave() -> None:
    """Each leave has its own; ``None`` for one not read."""
    maternity = clause(PublicLeave.MATERNITY)
    payer = PublicPayer((maternity, clause(PublicLeave.PATERNITY)))

    assert payer.clause(PublicLeave.MATERNITY) is maternity
    assert payer.clause(PublicLeave.PARENTAL) is None


@pytest.mark.parametrize(
    ("leave", "limits"),
    [
        (PublicLeave.PARENTAL, {}),
        (PublicLeave.MARRIAGE, {}),
        (PublicLeave.MEDICAL, {"max_days": 10}),
        (PublicLeave.CHILD_SICKNESS, {"max_days": 30}),
        (PublicLeave.CHILD_SICKNESS, {"child_age_years": 3}),
        (PublicLeave.MATERNITY, {"max_days": 30}),
        (PublicLeave.PARENTAL, {"max_days": 30, "child_age_years": 3}),
        (PublicLeave.PARENTAL, {"max_days": 0}),
        (PublicLeave.MATERNITY, {"share": Decimal("1.1")}),
        (PublicLeave.MATERNITY, {"share": Decimal(0)}),
    ],
)
def test_a_clause_states_the_limits_of_its_leave(
    leave: PublicLeave, limits: dict[str, Decimal]
) -> None:
    """The first days, and the age, only where the leave has them."""
    with pytest.raises(ValidationError):
        clause(leave, **limits)


def test_two_clauses_on_one_leave_are_refused() -> None:
    """The bundle holds one clause for each leave."""
    both = (clause(PublicLeave.MATERNITY),) * 2
    rules = InsuredAbsenceRules(employer_paid=both[:1])

    assert rules.employer_paid == both[:1]
    with pytest.raises(ValidationError, match="one clause for each leave"):
        InsuredAbsenceRules(employer_paid=both)


def _with_allowances(*allowances: tuple[str, bool, bool, int]) -> MonthPay:
    """Return a month of 1,000 of base with ``allowances``.

    Args:
        allowances: Code, whether an absence deducts it, whether it is in
            kind, and amount of each.

    Returns:
        The pay of the month.
    """
    held = tuple(
        (
            cast(
                "Allowance",
                SimpleNamespace(code=code, absence_relevant=relevant, in_kind=in_kind),
            ),
            Decimal(value),
        )
        for code, relevant, in_kind, value in allowances
    )
    month = _month("1000")
    return replace(month, chain=replace(month.chain, allowances=held))


@pytest.mark.parametrize(
    ("codes", "allowances", "part"),
    [
        (("risk",), (("risk", True, False, 250),), "0.2"),
        (
            ("risk", "harm"),
            (("risk", True, False, 250), ("harm", True, False, 0)),
            "0.2",
        ),
        (
            ("risk", "harm"),
            (("risk", True, False, 400), ("harm", True, False, 200)),
            "0.375",
        ),
        (("risk",), (("other", True, False, 250),), "0"),
        (("risk",), (("risk", False, False, 250),), "0"),
        (("risk",), (("risk", True, True, 250),), "0"),
        ((), (("risk", True, False, 250),), "0"),
    ],
)
def test_the_allowances_a_leave_leaves_out(
    codes: tuple[str, ...],
    allowances: tuple[tuple[str, bool, bool, int], ...],
    part: str,
) -> None:
    """Only those the days deduct: 250 of 1,250, 600 of 1,600."""
    rule = clause(
        PublicLeave.MATERNITY,
        share=Decimal("0.5"),
        not_paid=excluding(*codes) if codes else None,
    )
    month = _with_allowances(*allowances)

    assert excluded_part(month, rule) == Decimal(part)
    assert paid_share(month, rule) == (1 - Decimal(part)) / 2


def test_a_list_of_allowances_names_one_at_least() -> None:
    """An empty list would leave nothing out."""
    with pytest.raises(ValidationError):
        clause(PublicLeave.MATERNITY, not_paid=excluding())
