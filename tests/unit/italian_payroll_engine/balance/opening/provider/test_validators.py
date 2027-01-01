"""Errors for opening balances identify the rejected imported facts."""

from decimal import Decimal

import pytest

from italian_payroll_engine.balance.opening.provider.validators import (
    check_bases,
    check_carried,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)


def test_late_surtax_error_identifies_obligation_and_context() -> None:
    """An obligation determined in the opening year cannot be carried into it."""
    obligation = SurtaxObligation.open(
        SurtaxComponent.REGIONAL_BALANCE, 2026, "I452", Decimal(9)
    )
    with pytest.raises(InvalidInputError) as info:
        check_carried(2026, None, (obligation,))

    assert info.value.field == "OpeningBalances.surtax_obligations"
    assert info.value.feature == "opening_balances"
    assert str(info.value) == (
        "OpeningBalances.surtax_obligations must be determined by "
        "the conguaglio of a year before 2026; got [('regional_balance', 2026)]"
    )


def test_missing_inps_base_error_identifies_year_and_context() -> None:
    """A closed run requires a base for its competence year."""
    run = PayrollRunId(2025, 12, RunKind.REGULAR)
    with pytest.raises(InvalidInputError) as info:
        check_bases((), (run,), ())

    assert info.value.field == "OpeningBalances.inps_bases"
    assert info.value.feature == "opening_balances"
    assert str(info.value) == (
        "OpeningBalances.inps_bases has no base for the competence years "
        "[2025] of the runs already closed: state the INPS base of "
        "this employment and of the other employments of each year"
    )
