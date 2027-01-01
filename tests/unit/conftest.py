"""No unit test calculates a payslip.

A unit test checks one module.  During these tests, and while their modules
are imported, a payroll run raises :class:`PayslipInUnitTestError`: a test
that needs one belongs to ``tests/integration`` or ``tests/knowledge``.
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Final, NoReturn

import pytest

from italian_payroll_engine.period.services import calculate_period

if TYPE_CHECKING:
    from collections.abc import Generator

__all__ = ["PayslipInUnitTestError"]

_FOLDER: Final = Path(__file__).parent


class PayslipInUnitTestError(BaseException):
    """A unit test calculated a payslip.

    Not an ``Exception``, so no test that expects an error can hide it.
    """


def _refuse(*_args: object, **_facts: object) -> NoReturn:
    from tests.unit.conftest import (  # noqa: PLC0415
        PayslipInUnitTestError as Refused,
    )

    msg = "a unit test calculates no payslip: see tests/README.md"
    raise Refused(msg)


@contextmanager
def _no_payslip() -> Generator[None, None, None]:
    """Refuse every payroll run, also through names imported before."""
    code = calculate_period.__code__
    calculate_period.__code__ = _refuse.__code__
    try:
        yield
    finally:
        calculate_period.__code__ = code


@pytest.hookimpl(wrapper=True)
def pytest_make_collect_report(
    collector: pytest.Collector,
) -> Generator[None, object, object]:
    """Refuse a payslip calculated while a unit test module is imported.

    Returns:
        What the other implementations return.
    """
    if not collector.path.is_relative_to(_FOLDER):
        return (yield)
    with _no_payslip():
        return (yield)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item: pytest.Item) -> Generator[None, object, object]:
    """Refuse a payslip in the fixtures and in the test.

    pytest calls this hook for the tests of every folder: the others run as
    they are.

    Returns:
        What the other implementations return.
    """
    if not item.path.is_relative_to(_FOLDER):
        return (yield)
    with _no_payslip():
        return (yield)
