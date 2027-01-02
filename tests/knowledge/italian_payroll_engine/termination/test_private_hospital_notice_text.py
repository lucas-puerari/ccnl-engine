"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 23 (p. 31), Art. 72 (p. 98)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    Apprentice,
    CommissionFacts,
    FixedTerm,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_CCNL = "sanita-privata-aiop-aris"
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_notice_at_withdrawal_from_completed_apprenticeship() -> None:
    """Fifteen days of A at 90%: 1,467.45 x 0.90 x 13/12 x 15/30 = 715.38."""
    ended = date(2026, 3, 31)
    contract = Apprentice(
        months_elapsed=11,
        track="Apprendistato professionalizzante 18 mesi",
        training_ends_on=ended,
        hired_on_unemployment_benefit=False,
    )
    worker = Leaver(_CCNL, "A", date(2025, 4, 1), contract=contract)
    result = terminate(worker, date(2026, 3, 10), ended=ended)
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_last_day"] == "2026-04-15"
    assert due.inputs["unworked_days"] == "15"
    assert due.amount == Decimal("715.38")
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    # Art. 73: March 1,320.71, three thirteenth accruals 330.18, notice 715.38.
    assert tfr.inputs["base"] == Decimal("2366.27")


@pytest.mark.parametrize(
    ("term", "days", "amount"),
    [(date(2026, 4, 29), "4", "217.60"), (date(2028, 2, 29), "30", "1631.98")],
    ids=["four-blocks", "over-one-year"],
)
def test_fixed_term_notice_counts_contracted_days(
    term: date, days: str, amount: str
) -> None:
    """One day per 15 contracted days, capped at 30; 1,506.44 x 13/12 x days/30."""
    contract = FixedTerm(renewals=0, term_ends_on=term)
    worker = Leaver(_CCNL, "A1", date(2026, 3, 1), contract=contract)
    result = terminate(worker, date(2026, 3, 15))
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["unworked_days"] == days
    assert due.amount == Decimal(amount)


_LEAVER = Leaver(_CCNL, "C", date(2024, 1, 1))


@pytest.mark.parametrize(
    ("average", "act", "ended", "amount"),
    [
        ("37.50", date(2026, 3, 31), date(2026, 3, 31), "1991.41"),
        ("89.10", date(2026, 3, 31), date(2026, 3, 31), "2043.01"),
        ("37.50", date(2026, 3, 16), date(2026, 3, 31), "995.71"),
        ("0", date(2026, 3, 31), date(2026, 3, 31), "1953.91"),
    ],
    ids=["award", "award-and-home-care", "part-of-the-notice", "none"],
)
def test_the_indemnity_holds_the_average_of_the_award_and_home_care(
    average: str, act: date, ended: date, amount: str
) -> None:
    """Art. 72 p. 98, art. 2121 c.c.: 1,803.61 x 13/12 = 1,953.91 a month.

    450.00 / 12 = 37.50 and ten home days at 5.16 = 51.60 are added as they are:
    the thirteenth of Art. 66 names neither.  Fifteen days are the half.  Art. 73
    names the indemnity, so the TFR base moves with it.
    """
    stated = CommissionFacts(notice_average=Decimal(average))
    result = terminate(_LEAVER, act, ended=ended, commission=stated)
    due = decision(result, "notice_indemnity_due")
    assert due.amount == Decimal(amount)
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    # March 1,803.61 and three twelfths of the thirteenth, 450.90.
    assert tfr.inputs["base"] == Decimal("2254.51") + Decimal(amount)
    assert "notice_variable_average_unstated" not in {i.code for i in result.issues}


def test_an_unstated_average_is_a_notice() -> None:
    """The indemnity is paid without it, and the run is not blocked by it."""
    result = terminate(_LEAVER, date(2026, 3, 31))
    assert decision(result, "notice_indemnity_due").amount == Decimal("1953.91")
    (issue,) = (
        i for i in result.issues if i.code == "notice_variable_average_unstated"
    )
    assert not issue.blocks
    assert "37.50 a month" in issue.message


def test_a_resignation_owes_the_same_pay() -> None:
    """Art. 72: "La parte che risolve [...] deve corrispondere all'altra"."""
    stated = CommissionFacts(notice_average=Decimal("37.50"))
    result = terminate(
        _LEAVER, date(2026, 3, 31), TerminationCause.RESIGNATION, commission=stated
    )
    amounts = [d.amount for d in result.decisions if d.reason_code.startswith("notice")]
    assert amounts == [Decimal("1991.41")]


def test_the_other_averages_of_a_commission_stay_refused() -> None:
    """The clause is on the notice alone: no one here is paid by commission."""
    stated = CommissionFacts(year_average=Decimal("37.50"))
    with pytest.raises(InvalidInputError, match="year_average"):
        terminate(_LEAVER, date(2026, 3, 31), commission=stated)
