"""Hand oracle: increments on the old table until a length of service.

Legno arredamento art. 40: those matured by 31 December 2026 keep the old amount
until 144 months of service.  Here 9 EUR until 2026 and 11 from 2027, one each 24
months, five at most.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.seniority.definitions.models import HeldSteps
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.maturation.models import JanuaryCycle
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.seniority.repricing.rules import promoted_seniority
from italian_payroll_engine.seniority.rules import _seniority_amount

_SERIES = TimeSeries(
    periods=(
        ValidityPeriod(
            valid_from=date(2023, 7, 1), valid_until=date(2027, 1, 1), value=Decimal(9)
        ),
        ValidityPeriod(
            valid_from=date(2027, 1, 1), valid_until=date(2028, 1, 1), value=Decimal(11)
        ),
        ValidityPeriod(
            valid_from=date(2028, 1, 1), valid_until=None, value=Decimal(12)
        ),
    )
)
_HELD = HeldSteps(
    matured_until=date(2026, 12, 31),
    until_months=144,
    provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
)
_RULES = SeniorityIncrements(
    cadence_months=24,
    maximum_count=5,
    amount_by_level={"A": _SERIES},
    held_steps=_HELD,
)


def _amount(
    day: date,
    months: int | None,
    count: int,
    rules: SeniorityIncrements = _RULES,
) -> Decimal:
    return _seniority_amount(
        rules,
        "A",
        count,
        day,
        worker_category=None,
        is_apprentice=False,
        seniority_months=months,
    )


@pytest.mark.parametrize(
    ("day", "months", "count", "amount"),
    [
        pytest.param(date(2026, 12, 1), 72, 3, 27, id="december-2026"),
        pytest.param(date(2026, 12, 31), 72, 3, 27, id="last-day"),
        # The third step matured in December 2026, paid from January 2027.
        pytest.param(date(2027, 1, 1), 72, 3, 27, id="matured-in-december"),
        # Matured in January 2027, paid from February: 9 + 9 + 11.
        pytest.param(date(2027, 2, 1), 72, 3, 29, id="matured-in-january"),
        pytest.param(date(2027, 2, 1), 73, 3, 27, id="the-month-before"),
        # In 2028 the later step follows the table, the held ones do not.
        pytest.param(date(2028, 2, 1), 84, 3, 30, id="table-of-2028"),
        pytest.param(date(2027, 1, 1), 143, 5, 45, id="a-month-short"),
        pytest.param(date(2027, 2, 1), 144, 5, 55, id="twelve-years"),
        pytest.param(date(2027, 1, 1), 300, 5, 55, id="long-before"),
        pytest.param(date(2027, 1, 1), None, 3, 33, id="service-not-stated"),
    ],
)
def test_the_steps_matured_by_2026_keep_the_old_amount(
    day: date, months: int | None, count: int, amount: int
) -> None:
    """9 for the steps of before, 11 for the later ones and after 144 months."""
    assert _amount(day, months, count) == amount


def test_the_first_step_may_have_a_cadence_of_its_own() -> None:
    """First at 12 months: 36 months in February 2027 are steps of 2025 and 2027."""
    rules = _RULES.model_copy(update={"first_cadence_months": 12})

    assert _amount(date(2027, 2, 1), 36, 2, rules) == 20


def test_without_the_clause_every_step_has_the_table_of_the_run() -> None:
    """Every other agreement: 3 x 11."""
    rules = _RULES.model_copy(update={"held_steps": None})

    assert _amount(date(2027, 1, 1), 72, 3, rules) == 33


def test_the_run_passes_the_months_to_the_clause() -> None:
    """Three steps matured by 2026: 27 in March 2027, 33 without the clause."""
    day = date(2027, 3, 1)
    fact = SeniorityFact(74, day, SenioritySource.EMPLOYER_RECORDS)

    def paid(rules: SeniorityIncrements) -> Decimal:
        return promoted_seniority(rules, "A", None, fact, 74, day, worker_category=None)

    assert paid(_RULES) == 27
    assert paid(_RULES.model_copy(update={"held_steps": None})) == 33


@pytest.mark.parametrize(
    "update",
    [
        pytest.param({"priced_at_maturation": True}, id="two-clauses"),
        pytest.param(
            {
                "january_cycle": JanuaryCycle(anchor_year=2020, anchor_month=1),
                "effective_from": "next_january",
            },
            id="january-cycle",
        ),
    ],
)
def test_the_clause_needs_flat_steps(update: dict[str, object]) -> None:
    """Refused rather than left unread."""
    data = {**_RULES.model_dump(), **update}

    with pytest.raises(ValidationError, match="held_steps needs flat increments"):
        SeniorityIncrements.model_validate(data)
