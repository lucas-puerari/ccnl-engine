"""The runs of a competence year plan: a month or a run id of the year, once."""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.year.competence.validators import run_key, runs_keyed

_PATH = "CompetenceYearPlan.periods[x]"


def _amount(value: object, _path: str) -> object:
    return value


@pytest.mark.parametrize("key", ["thirteenth", "2026-13", 13, "2025-12-thirteenth"])
def test_what_names_no_run_of_the_year_is_refused(key: object) -> None:
    """The error names the field and the two accepted forms of a key."""
    with pytest.raises(InvalidInputError) as error:
        run_key(2026, key, _PATH)

    assert error.value.field == _PATH
    assert error.value.feature == "competence_year_plan"
    assert str(error.value).startswith(
        f"{_PATH} must be keyed by a month 1-12 or a run id of 2026 such as "
        f"'2026-12-thirteenth'; got {key!r}"
    )


def test_a_month_and_its_run_id_are_one_run() -> None:
    """The second key is refused, named by its own path."""
    regular = run_key(2026, 6, _PATH)

    with pytest.raises(InvalidInputError) as error:
        runs_keyed(2026, {6: 1, regular: 2}, "periods", _amount)

    assert error.value.field == f"CompetenceYearPlan.periods[{regular!r}]"
    assert error.value.feature == "competence_year_plan"
    assert str(error.value).startswith(
        f"periods names run {regular!r} twice (by month and by run id); supply it once"
    )
