"""Hooks of the tests mutmut runs."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from scripts.quality.mutation.order import distance, mutated_module

if TYPE_CHECKING:
    import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Run first the tests nearest to the mutated module."""
    if module := mutated_module(os.environ.get("MUTANT_UNDER_TEST", "")):
        items.sort(key=lambda item: (distance(item.nodeid.split("::")[0], module)))
