"""The category of a quadro and the role `quadro` are one fact (L. 190/1985)."""

from __future__ import annotations

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.category.models import (
    QUADRO_ROLE,
    parse_worker_category,
    roles_with_category,
    stated_category,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent, WorkerCategory

_QUADRO = frozenset({"quadro"})
_NIGHT = frozenset({"notturno"})


@pytest.mark.parametrize(
    ("roles", "category", "held"),
    [
        (None, WorkerCategory.QUADRO, _QUADRO),
        (frozenset(), WorkerCategory.QUADRO, _QUADRO),
        (_NIGHT, WorkerCategory.QUADRO, _QUADRO | _NIGHT),
        (None, WorkerCategory.IMPIEGATO, frozenset()),
        (_NIGHT, WorkerCategory.IMPIEGATO, _NIGHT),
        (None, WorkerCategory.DIRIGENTE, frozenset()),
        (None, None, frozenset()),
        (_QUADRO, None, _QUADRO),
    ],
)
def test_only_a_stated_quadro_holds_the_role(
    roles: frozenset[str] | None,
    category: WorkerCategory | None,
    held: frozenset[str],
) -> None:
    """No other category unlocks a role; the roles stated stay."""
    assert roles_with_category(roles, category) == held


@pytest.mark.parametrize(
    "category",
    [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.DIRIGENTE],
)
def test_the_role_with_another_category_is_refused(category: WorkerCategory) -> None:
    """The message names the two facts and what to change."""
    with pytest.raises(InvalidInputError) as error:
        stated_category(category, _QUADRO | _NIGHT)

    assert error.value.field == "Employment.roles"
    assert error.value.feature == "worker_category"
    assert str(error.value) == (
        f"the role 'quadro' contradicts the category '{category.value}': state the "
        "category 'quadro' for a quadro, or leave the role out of Employment.roles"
    )


@pytest.mark.parametrize(
    ("roles", "category"),
    [
        (_QUADRO, WorkerCategory.QUADRO),
        (_QUADRO, None),
        (None, WorkerCategory.IMPIEGATO),
        (_NIGHT, WorkerCategory.IMPIEGATO),
    ],
)
def test_what_does_not_contradict_is_accepted(
    roles: frozenset[str] | None, category: WorkerCategory | None
) -> None:
    """The role alone, both together, or another role."""
    assert stated_category(category, roles) is category


def test_the_employment_checks_it() -> None:
    """A category given as a string is read first."""
    with pytest.raises(InvalidInputError, match="contradicts the category 'impiegato'"):
        Employment(
            ccnl_id="edilizia-ance-impiegati",
            level_code="7",
            contract_type=Permanent(),
            category="impiegato",  # type: ignore[arg-type]
            roles=frozenset({QUADRO_ROLE}),
        )


def test_an_unknown_category_is_refused_with_the_accepted_ones() -> None:
    """The four categories of art. 2095 c.c. are what a caller may state."""
    with pytest.raises(InvalidInputError) as error:
        parse_worker_category("apprendista")

    assert error.value.field == "Employment.category"
    assert error.value.feature == "worker_category"
    assert str(error.value).startswith(
        "unknown worker category 'apprendista'; expected one of "
        "'operaio', 'impiegato', 'quadro', 'dirigente'"
    )


def test_a_category_is_read_from_its_value_or_left_unstated() -> None:
    """The lowercase Italian name, or ``None``."""
    assert parse_worker_category("impiegato") is WorkerCategory.IMPIEGATO
    assert parse_worker_category(None) is None
