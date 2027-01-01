"""The whole of what a refused input tells the caller."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from collections.abc import Callable


def assert_refused(
    build: Callable[[], object], message: str, field: str | None, feature: str
) -> None:
    """``build`` is refused with this message, field and feature."""
    with pytest.raises(InvalidInputError) as refused:
        build()
    error = refused.value
    assert (str(error), error.field, error.feature) == (message, field, feature)
