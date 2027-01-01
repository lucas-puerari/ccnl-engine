"""No unit test calculates a payslip.

A unit test checks one module.  During these tests, and while their modules
are imported, a payroll run raises :class:`PayslipInUnitTestError`: a test
that needs one belongs to ``tests/integration`` or ``tests/knowledge``.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, NoReturn

import pytest

from italian_payroll_engine.period.services import calculate_period

if TYPE_CHECKING:
    from collections.abc import Generator, Iterator

__all__ = ["PayslipInUnitTestError"]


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
def pytest_make_collect_report() -> Iterator[None]:
    """Refuse a payslip calculated while a test module is imported."""
    with _no_payslip():
        return (yield)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol() -> Iterator[None]:
    """Refuse a payslip in the fixtures and in the test."""
    with _no_payslip():
        return (yield)
