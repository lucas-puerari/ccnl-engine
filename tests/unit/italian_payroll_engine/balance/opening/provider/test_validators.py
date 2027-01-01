"""Errors for opening balances identify the rejected imported facts."""

from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import ROUND_UP, Decimal, localcontext
from functools import partial

import pytest

from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.balance.opening.provider.validators import (
    check_bases,
    check_carried,
    items,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall

_opening_balances = partial(
    OpeningBalances, tax_year=2026, inps_bases=(), recoveries=(), surtax_obligations=()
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


def _opening_balance_with_subcent_amount_under_round_up() -> OpeningBalances:
    # At precision 3, 9.991 quantizes half up to 9.99. Rounding up instead
    # would need four digits for 10.00, which cannot fit in this context.
    with localcontext(prec=3, rounding=ROUND_UP):
        return _opening_balances(gross=Decimal("9.991"))


@pytest.mark.parametrize(
    ("validate", "field", "message"),
    [
        pytest.param(
            partial(_opening_balances, tax_year=2019),
            "tax_year",
            None,
            id="before-2020",
        ),
        pytest.param(
            partial(_opening_balances, tax_year=10000),
            "tax_year",
            None,
            id="after-9999",
        ),
        pytest.param(
            _opening_balance_with_subcent_amount_under_round_up,
            "gross",
            None,
            id="subcent-rejection-independent-of-context-rounding",
        ),
        pytest.param(
            partial(_opening_balances, trattamento_due=Decimal("0.001")),
            "trattamento_due",
            None,
            id="optional-amount-finer-than-a-cent",
        ),
        pytest.param(
            partial(_opening_balances, trattamento_reason="FULL_AMOUNT"),
            "trattamento_reason",
            None,
            id="reason-not-lower-snake-case",
        ),
        pytest.param(
            partial(
                _opening_balances, sickness_known_from=datetime(2026, 1, 1, tzinfo=UTC)
            ),
            "sickness_known_from",
            None,
            id="date-not-datetime",
        ),
        pytest.param(
            partial(
                check_carried,
                2026,
                DeferredShortfall(
                    2024, date(2024, 12, 10), date(2024, 12, 1), Decimal(1)
                ),
                (),
            ),
            "deferred_shortfall",
            "OpeningBalances.deferred_shortfall must be deferred by the "
            "conguaglio of 2025; got 2024",
            id="deferral-not-from-previous-year",
        ),
        pytest.param(
            partial(items, "2026-01-regular", "competence_runs", PayrollRunId),
            "competence_runs",
            None,
            id="collection-not-a-tuple-or-list",
        ),
    ],
)
def test_invalid_opening_fact_identifies_field_and_feature(
    validate: Callable[[], object], field: str, message: str | None
) -> None:
    """An invalid imported fact reports its field and opening-balances feature."""
    with pytest.raises(InvalidInputError) as info:
        validate()

    assert info.value.field == f"OpeningBalances.{field}"
    assert info.value.feature == "opening_balances"
    if message is not None:
        assert str(info.value) == message
