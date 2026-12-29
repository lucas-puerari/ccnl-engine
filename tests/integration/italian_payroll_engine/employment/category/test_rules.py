"""Worker category resolution against CCNL levels and seniority rules."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import (
    WorkerCategory,
    parse_worker_category,
)
from italian_payroll_engine.employment.category.rules import resolve_worker_category
from italian_payroll_engine.errors import InvalidInputError

_FISE = load_ccnl("servizi-postali-appalto-fise")
_COMMERCIO = load_ccnl("commercio-confcommercio")


class TestParseWorkerCategory:
    """String values are normalized; unknown values are rejected."""

    def test_none_stays_none(self) -> None:
        """No category stays absent."""
        assert parse_worker_category(None) is None

    def test_string_value_becomes_member(self) -> None:
        """The lowercase string value maps to its member."""
        assert parse_worker_category("impiegato") is WorkerCategory.IMPIEGATO

    def test_unknown_value_raises(self) -> None:
        """A value outside the enum is rejected."""
        with pytest.raises(InvalidInputError, match="unknown worker category"):
            parse_worker_category("manager")


class TestRequiresCategory:
    """A level needs a category when its increments exist only per category."""

    def test_fise_levels_require_category(self) -> None:
        """Every FISE level has increments only per category."""
        si = _FISE.parameters.seniority_increments
        assert all(si.requires_category(level.code) for level in _FISE.levels)

    def test_level_without_category_amounts_does_not(self) -> None:
        """Commercio increments do not depend on the category."""
        si = _COMMERCIO.parameters.seniority_increments
        assert not si.requires_category("4")


class TestResolveWorkerCategory:
    """Declared category, level category and seniority rules combine here."""

    def test_declared_category_is_used_on_open_level(self) -> None:
        """A level open to several categories uses the declared one."""
        level = _FISE.level_by_code("2")
        resolved = resolve_worker_category(_FISE, level, WorkerCategory.IMPIEGATO)
        assert resolved is WorkerCategory.IMPIEGATO

    def test_an_unknown_category_stays_unknown(self) -> None:
        """FISE pays by category: the run names the fact, nothing is refused."""
        level = _FISE.level_by_code("2")
        assert resolve_worker_category(_FISE, level, None) is None

    def test_level_fixes_category_when_none_declared(self) -> None:
        """A single-category level supplies its category."""
        level = _COMMERCIO.level_by_code("Q")
        resolved = resolve_worker_category(_COMMERCIO, level, None)
        assert resolved is WorkerCategory.QUADRO

    def test_declared_category_matching_level_is_accepted(self) -> None:
        """Declaring the level category is accepted."""
        level = _COMMERCIO.level_by_code("Q")
        resolved = resolve_worker_category(_COMMERCIO, level, "quadro")
        assert resolved is WorkerCategory.QUADRO

    def test_declared_category_conflicting_with_level_raises(self) -> None:
        """A category the level does not admit is rejected."""
        level = _COMMERCIO.level_by_code("Q")
        with pytest.raises(InvalidInputError, match="not admitted by level 'Q'"):
            resolve_worker_category(_COMMERCIO, level, WorkerCategory.IMPIEGATO)

    def test_the_refusal_names_what_to_state(self) -> None:
        """The category of the level alone, when no level has the declared one."""
        level = _COMMERCIO.level_by_code("Q")
        alone = _COMMERCIO.model_copy(update={"levels": (level,)})
        with pytest.raises(InvalidInputError) as refused:
            resolve_worker_category(alone, level, WorkerCategory.IMPIEGATO)
        assert str(refused.value).endswith("to category 'quadro': state 'quadro'")
