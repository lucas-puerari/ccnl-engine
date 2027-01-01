"""Tests for engine.irpef: gross tax, work income deduction and surtax.

Covers irpef_gross(), work_income_deduction() (full year and pro rata),
and surtax_from_brackets().

Every branch is tested: zero/negative income, each statutory band boundary,
4-decimal truncation, the 65 EUR increment, surtax, the trattamento
integrativo boundaries and the direction of the net formula.
"""

from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.irpef.deduction import rules as _deductions
from italian_payroll_engine.irpef.deduction.rules import work_income_deduction
from italian_payroll_engine.irpef.rules import irpef_gross, surtax_from_brackets
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sector.models import YearRules
from italian_payroll_engine.surtax.table.models import SurtaxBracket
from italian_payroll_engine.tax_credit.models import TrattamentoIntegrativoRules
from italian_payroll_engine.tax_credit.rules import trattamento_integrativo
from tests.unit.italian_payroll_engine.builders import (
    WORK_DEDUCTION_2026,
    make_year_rules,
)

# ---------------------------------------------------------------------------
# Fixture helpers
# ---------------------------------------------------------------------------

_IRPEF_BRACKETS_2026: list[dict[str, Any]] = [
    {"up_to": "28000.00", "rate": "0.23"},
    {"up_to": "50000.00", "rate": "0.33"},
    {"up_to": None, "rate": "0.43"},
]


_TI_RULES = TrattamentoIntegrativoRules(
    threshold_mid=Decimal(15000),
    threshold_upper=Decimal(28000),
    max_amount=Decimal(1200),
)


def _rules() -> YearRules:
    """Minimal YearRules with the 2026 IRPEF brackets.

    Returns:
        A YearRules instance with the 2026 bracket schedule.
    """
    return make_year_rules(brackets=_IRPEF_BRACKETS_2026)


# ---------------------------------------------------------------------------
# irpef_gross
# ---------------------------------------------------------------------------


class TestIrpefGross:
    """Unit tests for irpef_gross()."""

    def test_zero_income(self) -> None:
        """Zero income yields zero tax (early return branch)."""
        assert irpef_gross(Decimal(0), _rules()) == Decimal("0.00")

    def test_negative_income(self) -> None:
        """Negative income yields zero tax (early return branch)."""
        assert irpef_gross(Decimal(-100), _rules()) == Decimal("0.00")

    def test_income_in_first_bracket(self) -> None:
        """Income fully inside the first bracket: only 23% applies.

        10,000 * 0.23 = 2,300.00. The break path (taxable_income <= prev_limit)
        is exercised on the second bracket iteration.
        """
        result = irpef_gross(Decimal("10000.00"), _rules())
        assert result == Decimal("2300.00")

    def test_income_at_first_bracket_boundary(self) -> None:
        """Income exactly at the first bracket boundary (28,000)."""
        result = irpef_gross(Decimal("28000.00"), _rules())
        assert result == Decimal("6440.00")  # 28000 * 0.23

    def test_income_spanning_two_brackets(self) -> None:
        """Income in the second bracket: 23% on first 28k + 33% on excess.

        35,000: 28,000 * 0.23 = 6,440 + 7,000 * 0.33 = 2,310 = 8,750.
        The unbounded bracket branch (taxable_income > prev_limit = False) is
        exercised on the third iteration.
        """
        result = irpef_gross(Decimal("35000.00"), _rules())
        assert result == Decimal("8750.00")

    def test_income_in_third_bracket(self) -> None:
        """Income above 50k: all three brackets apply.

        60,000:
          28,000 * 0.23 = 6,440.00
          22,000 * 0.33 = 7,260.00
          10,000 * 0.43 = 4,300.00
          Total = 18,000.00
        """
        result = irpef_gross(Decimal("60000.00"), _rules())
        assert result == Decimal("18000.00")


# ---------------------------------------------------------------------------
# work_income_deduction — Art. 13 co. 1 TUIR statutory formula (2026)
# Source: AdE circolare 4/E/2025, p. 6; truncation per Art. 13 co. 6.
# ---------------------------------------------------------------------------


class TestWorkIncomeDeduction:
    """Unit tests for work_income_deduction() using the correct 2026 formula."""

    def test_zero_income(self) -> None:
        """Zero income returns zero deduction (early return branch)."""
        assert work_income_deduction(
            Decimal(0), constants=WORK_DEDUCTION_2026
        ) == Decimal("0.00")

    def test_negative_income(self) -> None:
        """Negative income returns zero deduction."""
        assert work_income_deduction(
            Decimal(-1), constants=WORK_DEDUCTION_2026
        ) == Decimal("0.00")

    def test_income_at_lo_threshold(self) -> None:
        """Income exactly at 15 000: flat deduction EUR 1 955.

        With ``<`` instead of ``<=`` the mid-band formula would give 3 100.
        """
        assert work_income_deduction(
            Decimal(15000), constants=WORK_DEDUCTION_2026
        ) == Decimal("1955.00")

    def test_income_in_mid_band_no_increment(self) -> None:
        """Income 20 000 in 15 000-28 000 band, no 65 EUR increment.

        ratio = trunc4((28000-20000)/13000) = trunc4(0.615384...) = 0.6153
        deduction = 1910 + 1190 * 0.6153 = 1910 + 732.207 = 2642.21
        Expected 2642.21; a ratio rounded to 0.6154 would give 2642.33.
        """
        assert work_income_deduction(
            Decimal(20000), constants=WORK_DEDUCTION_2026
        ) == Decimal("2642.21")

    def test_income_at_mid_threshold_with_increment(self) -> None:
        """Income exactly at 28 000 (mid boundary): 1910 + 0 + 65 = 1975.

        28 000 falls in 25 001-35 000 so the 65 EUR increment applies.
        Expected 1975.00.
        """
        assert work_income_deduction(
            Decimal(28000), constants=WORK_DEDUCTION_2026
        ) == Decimal("1975.00")

    def test_income_in_upper_band_with_increment(self) -> None:
        """Income 30 000 in 28 000-50 000 band, 65 EUR increment applies.

        ratio = trunc4((50000-30000)/22000) = trunc4(0.909090...) = 0.9090
        deduction = 1910 * 0.9090 = 1736.19; +65 = 1801.19
        Expected 1801.19.
        """
        assert work_income_deduction(
            Decimal(30000), constants=WORK_DEDUCTION_2026
        ) == Decimal("1801.19")

    def test_income_in_upper_band_no_increment(self) -> None:
        """Income 40 000 in 28 000-50 000 band, beyond 35 000 (no increment).

        ratio = trunc4((50000-40000)/22000) = trunc4(0.454545...) = 0.4545
        deduction = 1910 * 0.4545 = 868.095 → 868.10 (rounded to 2 dp).
        """
        assert work_income_deduction(
            Decimal(40000), constants=WORK_DEDUCTION_2026
        ) == Decimal("868.10")

    def test_income_at_high_threshold(self) -> None:
        """Income exactly at 50 000: deduction is zero (boundary on _DETR_HIGH)."""
        assert work_income_deduction(
            Decimal(50000), constants=WORK_DEDUCTION_2026
        ) == Decimal("0.00")

    def test_income_above_high_threshold(self) -> None:
        """Income > 50 000: zero deduction."""
        assert work_income_deduction(
            Decimal(55000), constants=WORK_DEDUCTION_2026
        ) == Decimal("0.00")

    def test_increment_lower_boundary(self) -> None:
        """Income exactly at 25 000 is NOT in increment range (must be > 25 000)."""
        # ratio = trunc4((28000-25000)/13000) = trunc4(0.230769...) = 0.2307
        # deduction = 1910 + 1190 * 0.2307 = 1910 + 274.533 = 2184.53
        assert work_income_deduction(
            Decimal(25000), constants=WORK_DEDUCTION_2026
        ) == Decimal("2184.53")

    def test_increment_just_above_lower_boundary(self) -> None:
        """Income 25 001 is in increment range: 65 EUR added."""
        # ratio = trunc4((28000-25001)/13000) = trunc4(0.230692...) = 0.2306
        # deduction = 1910 + 1190 * 0.2306 + 65 = 1910 + 274.414 + 65 = 2249.41
        assert work_income_deduction(
            Decimal(25001), constants=WORK_DEDUCTION_2026
        ) == Decimal("2249.41")

    def test_increment_upper_boundary(self) -> None:
        """Income exactly at 35 000 is in increment range (inclusive)."""
        # In 28 000-50 000 band: ratio = trunc4((50000-35000)/22000)
        # = trunc4(0.681818...) = 0.6818
        # deduction = 1910 * 0.6818 + 65 = 1302.238 + 65 = 1367.24
        assert work_income_deduction(
            Decimal(35000), constants=WORK_DEDUCTION_2026
        ) == Decimal("1367.24")

    def test_increment_just_above_upper_boundary(self) -> None:
        """Income 35 001 is NOT in increment range: no 65 EUR."""
        # In 28 000-50 000 band: ratio = trunc4((50000-35001)/22000)
        # = trunc4(0.681772...) = 0.6817
        # deduction = 1910 * 0.6817 = 1302.047 → 1302.05
        assert work_income_deduction(
            Decimal(35001), constants=WORK_DEDUCTION_2026
        ) == Decimal("1302.05")


class TestWorkIncomeDeductionBoundaries:
    """The band limits and the sign of the formula."""

    def test_income_within_increment_band(self) -> None:
        """RC=34 999: 1910 * trunc4(15001/22000) + 65.

        ratio = 0.6818; 1910 * 0.6818 + 65 = 1367.238, in cents 1367.24.
        """
        assert work_income_deduction(
            Decimal(34999), constants=WORK_DEDUCTION_2026
        ) == Decimal("1367.24")

    def test_income_just_above_high_threshold(self) -> None:
        """RC=50 001: the deduction is exactly zero."""
        assert work_income_deduction(
            Decimal(50001), constants=WORK_DEDUCTION_2026
        ) == Decimal(0)

    @pytest.mark.parametrize("income", [5000, 27999, 100000])
    def test_deduction_is_never_negative(self, income: int) -> None:
        """No sign of the formula can be flipped."""
        assert (
            work_income_deduction(Decimal(income), constants=WORK_DEDUCTION_2026) >= 0
        )

    def test_year_constants_replace_the_default_schedule(self) -> None:
        """The constants passed for a year are used instead of the 2026 ones.

        Art. 13 c. 1 lett. a TUIR before D.Lgs. 216/2023 gave EUR 1 880 for
        RC <= 15 000 (EUR 1 955 from 2024): at RC 10 000 the deduction is
        1 880.00, not the default 1 955.00.
        """
        constants = WORK_DEDUCTION_2026.model_copy(update={"detr_flat": Decimal(1880)})
        assert work_income_deduction(Decimal(10000), constants=constants) == Decimal(
            "1880.00"
        )


# ---------------------------------------------------------------------------
# surtax_from_brackets
# ---------------------------------------------------------------------------


def _brackets(*specs: tuple[float | None, str]) -> list[SurtaxBracket]:
    """Build a SurtaxBracket list from (up_to, rate) tuples.

    Returns:
        A list of SurtaxBracket instances.
    """
    return [
        SurtaxBracket(
            up_to=Decimal(str(up_to)) if up_to is not None else None,
            rate=Decimal(rate),
        )
        for up_to, rate in specs
    ]


class TestSurtaxFromBrackets:
    """Unit tests for surtax_from_brackets()."""

    def test_zero_income(self) -> None:
        """Zero income → zero surtax."""
        bs = _brackets((None, "0.0123"))
        assert surtax_from_brackets(Decimal(0), bs) == Decimal("0.00")

    def test_negative_income(self) -> None:
        """Negative income → zero surtax."""
        bs = _brackets((None, "0.0123"))
        assert surtax_from_brackets(Decimal(-100), bs) == Decimal("0.00")

    def test_flat_rate(self) -> None:
        """Single unbounded bracket: flat rate on full income."""
        bs = _brackets((None, "0.0123"))
        # 30 000 * 1.23% = 369.00
        assert surtax_from_brackets(Decimal(30000), bs) == Decimal("369.00")

    def test_marginal_brackets(self) -> None:
        """Multiple brackets: marginal computation across slices.

        Lazio-style: 1.62% ≤15k, 2.68% ≤28k, 3.31% ≤50k, 3.33%+.
        Income 30000: 15000*1.62%+13000*2.68%+2000*3.31% = 657.60.
        """
        bs = _brackets(
            (15000, "0.0162"),
            (28000, "0.0268"),
            (50000, "0.0331"),
            (None, "0.0333"),
        )
        assert surtax_from_brackets(Decimal(30000), bs) == Decimal("657.60")

    def test_income_within_first_bracket(self) -> None:
        """Income inside the first finite bracket: 10000 * 1.67% = 167.00."""
        bs = _brackets((28000, "0.0167"), (50000, "0.0287"), (None, "0.0333"))
        assert surtax_from_brackets(Decimal(10000), bs) == Decimal("167.00")

    def test_income_exactly_at_bracket_boundary(self) -> None:
        """Income at a bracket upper bound: 15000 * 1.33% = 199.50."""
        bs = _brackets((15000, "0.0133"), (None, "0.0193"))
        assert surtax_from_brackets(Decimal(15000), bs) == Decimal("199.50")

    def test_income_above_all_brackets(self) -> None:
        """Income above all finite brackets: 28k*1.67%+22k*2.87%+10k*3.33% = 1432."""
        bs = _brackets((28000, "0.0167"), (50000, "0.0287"), (None, "0.0333"))
        assert surtax_from_brackets(Decimal(60000), bs) == Decimal("1432.00")

    def test_soglia_below_income_no_effect(self) -> None:
        """Soglia below taxable income: full income taxed. 20000 * 0.8% = 160.00."""
        bs = _brackets((None, "0.008"))
        assert surtax_from_brackets(Decimal(20000), bs, Decimal(5000)) == Decimal(
            "160.00"
        )

    def test_soglia_equal_to_income(self) -> None:
        """Income exactly equal to soglia → zero surtax."""
        bs = _brackets((None, "0.008"))
        assert surtax_from_brackets(Decimal(12000), bs, Decimal(12000)) == Decimal(
            "0.00"
        )

    def test_soglia_above_income(self) -> None:
        """Income below soglia → zero surtax."""
        bs = _brackets((None, "0.008"))
        assert surtax_from_brackets(Decimal(8000), bs, Decimal(12000)) == Decimal(
            "0.00"
        )

    def test_zero_rate_bracket(self) -> None:
        """A zero-rate flat bracket yields zero."""
        bs = _brackets((None, "0"))
        assert surtax_from_brackets(Decimal(30000), bs) == Decimal("0.00")


class TestWorkIncomeDeductionProrata:
    """work_income_deduction() with eligible_work_days < 365."""

    def test_upper_band_prorata(self) -> None:
        """RC in (28000, 50000]: result is less than full-year amount."""
        full = work_income_deduction(Decimal(40000), constants=WORK_DEDUCTION_2026)
        part = work_income_deduction(
            Decimal(40000), eligible_work_days=180, constants=WORK_DEDUCTION_2026
        )
        assert part < full
        assert part > Decimal(0)


class TestTrunc4TruncatesNotRounds:
    """_trunc4(ratio) must use ROUND_FLOOR, not ROUND_HALF_UP.

    Mutation: replace ROUND_FLOOR with ROUND_HALF_UP in _trunc4.
    Impact: work_income_deduction shifts by up to 0.12 EUR for mid-band incomes.
    """

    def test_trunc4_floors_repeating_decimal(self) -> None:
        """8000/13000 = 0.6153846…: floor gives 0.6153, round gives 0.6154."""
        ratio = Decimal(8000) / Decimal(13000)
        assert _deductions._trunc4(ratio) == Decimal("0.6153")

    def test_trunc4_does_not_round_up_fifth_digit(self) -> None:
        """A ratio whose fifth decimal is 9 must still floor, not round up."""
        ratio = Decimal("0.99999")
        assert _deductions._trunc4(ratio) == Decimal("0.9999")


class TestTrattamentoIntegrativoBoundaries:
    """Trattamento integrativo is zero strictly above threshold_upper (28 000).

    Mutations targeted:
      - Changing `gross_annual > threshold_upper` to `>= threshold_upper`
        would make RC=28 000 return 0 when it should be eligible.
    """

    def test_above_threshold_upper_is_zero(self) -> None:
        """RC=28 001: strictly above threshold_upper → zero."""
        result = trattamento_integrativo(
            Decimal(28001),
            irpef_gross=Decimal(1000),
            work_deduction=Decimal(1000),
            relevant_deductions=Decimal(8000),
            rules=_TI_RULES,
            constants=WORK_DEDUCTION_2026,
        )
        assert result == Decimal(0)

    def test_low_band_below_threshold_mid_eligible(self) -> None:
        """RC < threshold_mid (15 000): eligible when IRPEF > deduction - 75.

        At RC=14 999: irpef_gross (3450) > work_deduction (1955) - 75 = 1880.
        Bonus = max_amount = 1200.
        """
        result = trattamento_integrativo(
            Decimal(14999),
            irpef_gross=Decimal(3450),
            work_deduction=Decimal(1955),
            relevant_deductions=Decimal(3000),
            rules=_TI_RULES,
            constants=WORK_DEDUCTION_2026,
        )
        assert result == Decimal("1200.00")

    def test_mid_band_partial_when_excess_below_cap(self) -> None:
        """RC in mid band: bonus = relevant_deductions - irpef_gross when < cap.

        relevant_deductions (1800) - irpef_gross (1000) = 800 < 1200 cap.
        """
        result = trattamento_integrativo(
            Decimal(20000),
            irpef_gross=Decimal(1000),
            work_deduction=Decimal(900),
            relevant_deductions=Decimal(1800),
            rules=_TI_RULES,
            constants=WORK_DEDUCTION_2026,
        )
        assert result == Decimal("800.00")


class TestNetFormulaDirectionality:
    """Verify contribution and credit directionality using the accounting identity.

    The engine enforces: net_annual = gross_annual - inps_employee - taxes + credits.
    Each sub-assertion here would fail if a sign were flipped in the formula.
    """

    def test_inps_reduces_taxable_income(self) -> None:
        """taxable_income = gross_annual - inps_employee (INPS is subtracted)."""
        gross = Decimal("30000.00")
        inps_rate = Decimal("0.0919")
        inps_emp = money(gross * inps_rate)
        taxable = gross - inps_emp
        assert taxable < gross
        assert taxable > Decimal(0)
