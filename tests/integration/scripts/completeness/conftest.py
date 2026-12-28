"""The completeness report of the bundle, built once for the tests that read it."""

from __future__ import annotations

import pytest

from scripts.completeness import report


@pytest.fixture(scope="session")
def built() -> report.Report:
    """Assess the whole bundle: tens of seconds, the same for every test.

    Returns:
        The report; its rows are frozen, a test changes a copy.
    """
    return report.build_report()
