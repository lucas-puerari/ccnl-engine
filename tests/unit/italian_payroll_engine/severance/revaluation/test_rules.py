"""Direct checks of the TFR rate audit record and revaluation results."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
from italian_payroll_engine.severance.revaluation.models import (
    TfrPriceIndex,
    TfrRevaluationRate,
    TfrRevaluationRules,
    TfrSubstituteTax,
)
from italian_payroll_engine.severance.revaluation.rules import (
    TERMINATION,
    YEAR_END,
    _advanced_parts,
    _index_inputs,
    not_computed,
    revalue,
)


def test_not_computed_preserves_the_termination_moment() -> None:
    """An incomplete termination revaluation is still a termination record."""
    result = not_computed(
        TERMINATION, "required_fact_missing", {"fund": "unknown"}, missing=True
    )

    assert (result.moment, result.status, result.amount) == (
        TERMINATION,
        CalculationStatus.INCOMPLETE,
        None,
    )
    assert result.missing_fund is True


def _rules(december: str | None = "102") -> TfrRevaluationRules:
    """Build a 2% annual index increase with two individually available months.

    Returns:
        The synthetic rule and price series for 2026.
    """
    return TfrRevaluationRules(
        year=2026,
        rate=TfrRevaluationRate(fixed=Decimal("0.015"), index_share=Decimal("0.75")),
        price_index=TfrPriceIndex(
            previous_december=Decimal(100),
            december=None if december is None else Decimal(december),
            link_coefficient=Decimal(1),
            monthly=(Decimal(100), Decimal(102)),
        ),
        substitute_tax=TfrSubstituteTax(rate=Decimal("0.17")),
    )


@pytest.mark.parametrize(
    ("ended", "december", "expected"),
    [
        (None, "103", {"december_index": Decimal(103)}),
        (None, None, {"december_index": Decimal(0)}),
        (date(2026, 1, 14), "103", {"months": Decimal(0), "ended_on": "2026-01-14"}),
        (
            date(2026, 2, 15),
            "103",
            {
                "months": Decimal(2),
                "ended_on": "2026-02-15",
                "month_index": Decimal(102),
            },
        ),
        (
            date(2026, 12, 15),
            "103",
            {
                "months": Decimal(12),
                "ended_on": "2026-12-15",
                "month_index": Decimal(103),
            },
        ),
    ],
)
def test_index_record_distinguishes_last_month_and_december_fallback(
    ended: date | None, december: str | None, expected: dict[str, Decimal | str]
) -> None:
    """February 15 takes published February 102, not January 100 or December 103."""
    rate = Decimal("0.0175")
    assert _index_inputs(_rules(december), rate, ended) == {
        "fixed_rate": Decimal("0.015"),
        "index_share": Decimal("0.75"),
        "previous_december_index": Decimal(100),
        "link_coefficient": Decimal(1),
        "rate": rate,
        **expected,
    }


@pytest.mark.parametrize(
    ("moment", "december", "reason"),
    [
        (TERMINATION, "102", "termination_not_computed"),
        (YEAR_END, None, "price_index_not_published"),
        (YEAR_END, "90", "negative_rate"),
        (YEAR_END, "102", "revalued"),
    ],
)
def test_revalue_preserves_the_moment_and_taxes_only_a_computed_amount(
    moment: str, december: str | None, reason: str
) -> None:
    """€200 at 1.75% and €800 at 3% yield €27.50, less €4.68 fund tax."""
    advance = TfrAdvancePaid(date(2026, 2, 15), Decimal(200))
    result = revalue(moment, Decimal(1000), _rules(december), 2026, advances=(advance,))
    assert (result.moment, result.reason) == (moment, reason)
    assert result.missing_fund is False
    assert result.inputs["moment"] == moment
    assert result.inputs["fund"] == Decimal(1000)
    if moment == YEAR_END:
        assert result.inputs["advances_of_year"] == Decimal(200)
        assert result.inputs["fund_left"] == Decimal(800)
    if reason == "revalued":
        assert (result.status, result.amount, result.substitute_tax, result.net) == (
            CalculationStatus.FINAL,
            Decimal("27.50"),
            Decimal("4.68"),
            Decimal("22.82"),
        )
        assert result.inputs["revaluation_of_advances"] == Decimal("3.50")
        assert result.inputs["rate"] == Decimal("0.03")
        assert result.inputs["net_revaluation"] == Decimal("22.82")
    else:
        assert (result.status, result.amount, result.substitute_tax, result.net) == (
            CalculationStatus.INCOMPLETE,
            None,
            Decimal(0),
            None,
        )
        if reason == "negative_rate":
            # The fixed 1.5% plus 75% of a 10% index fall gives -6%.
            assert result.inputs["rate"] == Decimal("-0.06")


def test_revalue_computes_zero_when_the_index_drop_offsets_the_fixed_rate() -> None:
    """The fixed 1.5% plus 75% of a 2% index fall gives a valid zero rate."""
    result = revalue(YEAR_END, Decimal(1000), _rules("98"), 2026)

    assert result.status == CalculationStatus.FINAL
    assert result.amount == Decimal("0.00")


def test_an_advance_after_the_fund_is_spent_takes_no_part_of_it() -> None:
    """The first advance of 1,000 empties the fund; the 200 after take nothing."""
    first = TfrAdvancePaid(date(2026, 2, 15), Decimal(1000))
    second = TfrAdvancePaid(date(2026, 3, 15), Decimal(200))

    assert _advanced_parts(Decimal(1000), (first, second)) == (
        ((first, Decimal(1000)),),
        Decimal(0),
    )
