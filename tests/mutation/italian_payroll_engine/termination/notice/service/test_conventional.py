"""The conventional seniority of the notice (Commercio, Allegato 6)."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.service.rules import conventional_months
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.termination import (
    test_commercio_end_of_employment_text as text,
)

pytestmark = pytest.mark.census("commercio-confcommercio")

_FIELD = "NoticeIndemnityEvent.conventional_seniority_months"
_RULES = present(present(load_ccnl("commercio-confcommercio").work_rules).notice)


@pytest.mark.parametrize(
    ("stated", "counted"), [(None, 0), (0, 0), (1, 1), (36, 36), (37, 36)]
)
def test_the_months_counted(stated: int | None, counted: int) -> None:
    """'Cumulabili fino al limite di trentasei mesi'."""
    assert conventional_months(_RULES, stated) == counted


def test_a_ccnl_without_the_clause_refuses_them() -> None:
    """Zero is no statement of a title; one month is."""
    rules = _RULES.model_copy(update={"conventional_seniority_max_months": None})
    assert conventional_months(rules, 0) == 0
    with pytest.raises(InvalidInputError, match="no conventional seniority") as e:
        conventional_months(rules, 1)
    assert e.value.field == _FIELD


def test_the_months_are_a_whole_number() -> None:
    """None below zero."""
    with pytest.raises(InvalidInputError) as e:
        NoticeIndemnityEvent(date(2026, 3, 31), conventional_seniority_months=-1)
    assert e.value.field == _FIELD
    assert (
        NoticeIndemnityEvent(
            date(2026, 3, 31), conventional_seniority_months=0
        ).conventional_seniority_months
        == 0
    )


def test_the_notice_paid() -> None:
    """The band of five years, and the limit of 36 months."""
    text.test_the_conventional_seniority(date(2023, 1, 1), 24, "2102.73")
    text.test_the_conventional_seniority(date(2024, 1, 1), 60, "2078.63")
    text.test_the_conventional_seniority_leaves_a_resignation_as_it_is()
