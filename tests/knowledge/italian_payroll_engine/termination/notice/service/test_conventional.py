"""The conventional seniority of the notice (Commercio, Allegato 6)."""

from __future__ import annotations

from datetime import date

import pytest

from tests.knowledge.italian_payroll_engine.termination import (
    test_commercio_end_of_employment_text as text,
)

pytestmark = pytest.mark.census("commercio-confcommercio")


def test_the_notice_paid() -> None:
    """The band of five years, and the limit of 36 months."""
    text.test_the_conventional_seniority(date(2023, 1, 1), 24, "2102.73")
    text.test_the_conventional_seniority(date(2024, 1, 1), 60, "2078.63")
    text.test_the_conventional_seniority_leaves_a_resignation_as_it_is()
