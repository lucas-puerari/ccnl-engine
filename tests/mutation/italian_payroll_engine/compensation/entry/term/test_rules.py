"""The day each part of a placed fixed term starts, and who has no clause."""

from __future__ import annotations

from datetime import date
from itertools import starmap

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.term.rules import part_starts
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_RULE = load_ccnl("comunicazione-artigianato-confartigianato").fixed_term_entry_pay


@pytest.mark.parametrize(
    ("below", "months", "starts"),
    [
        ((2, 1), 12, [(2026, 1, 31), (2026, 7, 31)]),
        ((2, 1), 3, [(2026, 1, 31), (2026, 2, 28)]),
        ((2, 1), 1, [(2026, 1, 31), (2026, 1, 31)]),
        ((3, 2, 1), 10, [(2026, 1, 31), (2026, 4, 30), (2026, 7, 31)]),
    ],
)
def test_the_first_day_of_each_part(
    below: tuple[int, ...], months: int, starts: list[tuple[int, int, int]]
) -> None:
    """Whole months, the earlier parts the shorter ones."""
    assert _RULE is not None
    rule = _RULE.model_copy(update={"levels_below": below})

    found = part_starts(rule, date(2026, 1, 31), months)

    assert list(found) == list(starmap(date, starts))


def test_a_ccnl_without_the_clause_refuses_it() -> None:
    """Commercio sets no entry pay of a fixed term."""
    with pytest.raises(
        InvalidInputError,
        match=r"^commercio-confcommercio sets no entry pay of a fixed",
    ) as error:
        commercio_run(
            contract_type=FixedTerm(renewals=0, planned_months=12, entry_pay=True),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )
    assert (error.value.field, error.value.feature) == (
        "FixedTerm.entry_pay",
        "base_salary",
    )
