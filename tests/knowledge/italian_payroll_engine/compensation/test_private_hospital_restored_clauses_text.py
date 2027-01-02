"""Private-hospital incapacity pay, fixed term, discipline and paid leave."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"


def test_incapacity_reassignment_retains_previous_pay() -> None:
    """Art. 17: C 1,803.61 plus the retained D minus C difference of 150.26."""
    ordinary = commercio_run(ccnl_id=_CCNL, level_code="C")
    protected = commercio_run(
        ccnl_id=_CCNL,
        level_code="C",
        individual_elements=(
            IndividualElement(
                "incapacity_pay_protection", Decimal("150.26"), absorbable=False
            ),
        ),
    )
    assert ordinary.period_gross == Decimal("1803.61")
    assert protected.period_gross == Decimal("1953.87")


@pytest.mark.parametrize(
    ("term", "premium"), [(22, "117.23"), (21, "130.26"), (20, "156.31")]
)
def test_fixed_term_continuation_prices_days_nine_ten_and_eleven(
    term: int, premium: str
) -> None:
    """Art. 24(E): D 1,953.87/30 times 1.8, 2.0 and 2.4 daily quotas."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        employment_period=EmploymentPeriod(date(2025, 9, 1)),
        contract_type=FixedTerm(renewals=0, term_ends_on=date(2026, 3, term)),
    )
    assert amounts(result, "fixed_term_overrun") == [Decimal(premium)]


def test_four_hour_fine_is_a_net_withholding() -> None:
    """Art. 42: cap 4 x 1,953.87/156 = 50.10; do not reduce gross."""
    for asked, withheld in (("50.09", "50.09"), ("50.10", "50.10"), ("50.11", "50.10")):
        result = commercio_run(
            DisciplinaryFineEvent(date(2026, 3, 10), Decimal(asked)),
            ccnl_id=_CCNL,
            level_code="D",
        )
        assert [
            d.amount
            for d in result.decisions
            if d.reason_code == "disciplinary_fine_withheld"
        ] == [Decimal(withheld)]
        assert result.period_gross == Decimal("1953.87")


def test_disciplinary_suspension_at_ten_days_is_unpaid() -> None:
    """Art. 42 and 58: 8 working days of a ten-day spell at 1,953.87/26."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal("57.6"),
            end_date=date(2026, 3, 11),
            working_days=8,
            reason="disciplinary_suspension",
            no_pay_due=True,
            suspends_accrual=True,
        ),
        ccnl_id=_CCNL,
        level_code="D",
    )
    assert result.unpaid_absence_deduction == Decimal("601.19")


def test_disciplinary_suspension_cannot_cover_eleven_days() -> None:
    """Art. 42: the sanction cannot span an eleventh calendar day."""
    with pytest.raises(
        InvalidInputError, match=r"covers 10 day\(s\), not the 11 stated"
    ):
        commercio_run(
            AbsenceEvent(
                date(2026, 3, 2),
                Decimal("64.8"),
                end_date=date(2026, 3, 12),
                working_days=9,
                reason="disciplinary_suspension",
                no_pay_due=True,
                suspends_accrual=True,
            ),
            ccnl_id=_CCNL,
            level_code="D",
        )


def test_three_approved_serious_family_illness_days_keep_full_pay() -> None:
    """Art. 34(1)(j): three working days in a five-calendar-day span, no deduction."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 6),
            Decimal("21.6"),
            end_date=date(2026, 3, 10),
            working_days=3,
            reason="serious_family_illness",
            no_pay_due=False,
            suspends_accrual=False,
        ),
        ccnl_id=_CCNL,
        level_code="D",
    )
    assert result.unpaid_absence_deduction == 0
    assert result.period_gross == Decimal("1953.87")
