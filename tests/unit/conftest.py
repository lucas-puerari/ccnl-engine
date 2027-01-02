"""No unit test calculates a payslip.

A unit test checks one module.  During these tests, and while their modules
are imported, a payroll run raises :class:`PayslipInUnitTestError`: a test
that needs one belongs to ``tests/integration`` or ``tests/knowledge``.
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from types import FunctionType
from typing import TYPE_CHECKING, Final, NoReturn, cast

import pytest

from italian_payroll_engine.period import services
from italian_payroll_engine.period.services import calculate_period

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

    from italian_payroll_engine.period.results import PeriodResult

__all__ = ["PayslipInUnitTestError"]

_FOLDER: Final = Path(__file__).parent

# Keep the original code (including a mutmut trampoline, if installed). The
# copy shares the module globals, so it sees both mutants and patched steps.
_PERIOD_COORDINATOR: Final = FunctionType(
    calculate_period.__code__,
    calculate_period.__globals__,
    calculate_period.__name__,
    calculate_period.__defaults__,
    calculate_period.__closure__,
)
_PERIOD_COORDINATOR.__kwdefaults__ = calculate_period.__kwdefaults__
_PERIOD_STEPS: Final = {
    name: vars(services)[name] for name in ("build_context", "run_events", "post_run")
}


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


@pytest.fixture
def period_coordinator(request: pytest.FixtureRequest) -> Callable[..., PeriodResult]:
    """Expose the real period coordinator only to its own isolated tests.

    Returns:
        A guarded call to the original function (or mutmut dispatcher).
        It checks the module's steps on every call, after the test patches
        them. The public function and its imported aliases remain blocked.

    Raises:
        PayslipInUnitTestError: When requested from another test module or
            called with any of the guarded steps still in place.
    """
    own_test = _FOLDER / "italian_payroll_engine" / "period" / "test_services.py"
    if request.node.path != own_test:
        msg = "only the period coordinator test may call this fixture"
        raise PayslipInUnitTestError(msg)

    def run(*args: object, **kwargs: object) -> PeriodResult:
        unchanged = [
            name
            for name, original in _PERIOD_STEPS.items()
            if getattr(services, name) is original
        ]
        if unchanged:
            msg = (
                f"replace the period coordinator's steps first: {', '.join(unchanged)}"
            )
            raise PayslipInUnitTestError(msg)
        return cast("PeriodResult", _PERIOD_COORDINATOR(*args, **kwargs))

    return run


@contextmanager
def _no_payslip() -> Generator[None, None, None]:
    """Refuse every payroll run, also through names imported before."""
    code = calculate_period.__code__
    # Mutmut's dispatcher can have a closure. The refusal ignores its cells,
    # but Python still requires the replacement code to declare the same ones.
    calculate_period.__code__ = _refuse.__code__.replace(co_freevars=code.co_freevars)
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
