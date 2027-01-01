"""Historical fixed base of a fund by level, and the error when it is missing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.inputs import PENSION_FEATURE
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import resolve_terms

_DAY = date(2026, 6, 1)
_RULES = ComplementaryPensionRules(
    deduction_cap=Decimal("5300.00"), solidarity_rate=Decimal("0.10")
)


def _resolve(level_code: str) -> Decimal:
    """Return the fixed base of the PREVIAMBIENTE fund for ``level_code``.

    Returns:
        The fixed monthly base of the level on the day of the run.
    """
    terms = resolve_terms(
        load_ccnl("multiservizi-anip"),
        PensionFundEnrolment("PREVIAMBIENTE", Decimal("0.01"), False),
        None,
        _DAY,
        _RULES,
        apprentice=False,
        level_code=level_code,
    )
    return terms.fixed_level_base


def test_fixed_base_of_a_listed_level_is_the_printed_2001_base() -> None:
    """Level 2 of the multiservizi ANIP fund: 893.30 a month, frozen since 2001."""
    assert _resolve("2") == Decimal("893.30")


def test_missing_level_base_names_the_pension_feature() -> None:
    """An unlisted level is rejected under the pension fund feature."""
    with pytest.raises(InvalidInputError, match="lacks a fixed base") as raised:
        _resolve("unlisted")
    assert raised.value.feature == PENSION_FEATURE
