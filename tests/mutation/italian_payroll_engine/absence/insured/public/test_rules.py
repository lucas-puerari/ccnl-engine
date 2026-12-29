"""What each day of a leave keeps when a public administration pays it."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from fractions import Fraction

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
    extraordinary_share,
    paid_back,
    parental_shares,
    part_shares,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import clause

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
