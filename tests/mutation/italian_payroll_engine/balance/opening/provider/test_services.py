"""Imported balances: collections are tuples, errors name their field."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.obligation.models import RecoveryObligation
from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.severance.provision.models import TfrQuotaYtd
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall

_BASES = (InpsBaseYtd(2026, Decimal("100.00"), Decimal(0)),)
_PLAN = RecoveryPlan(
    kind="trattamento_integrativo",
    original_amount=Decimal(160),
    installment_amount=Decimal(20),
    installments_total=8,
    installments_posted=3,
)


def _balances(**overrides: object) -> OpeningBalances:
    """Return balances of tax year 2026 with no payment, replacing ``overrides``.

    Returns:
        The validated balances; the collections are empty unless stated.
    """
    required: dict[str, object] = {
        "inps_bases": _BASES,
        "recoveries": (),
        "surtax_obligations": (),
    }
    return OpeningBalances(
        tax_year=2026,
        **(required | overrides),  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("name", "value", "field"),
    [
        ("recoveries", (Decimal(1),), "OpeningBalances.recoveries[0]"),
        (
            "surtax_obligations",
            (Decimal(1),),
            "OpeningBalances.surtax_obligations[0]",
        ),
        ("tfr_quotas", (Decimal(1),), "OpeningBalances.tfr_quotas[0]"),
        (
            "entry_absence_hours",
            ((date(2026, 3, 1), Decimal(1)), (date(2026, 2, 1), Decimal(1))),
            "OpeningBalances.entry_absence_hours",
        ),
        (
            "entry_absence_hours",
            ((datetime(2026, 3, 2), Decimal(1)),),  # noqa: DTZ001
            "OpeningBalances.entry_absence_hours[0]",
        ),
        (
            "deferred_shortfall",
            Decimal(1),
            "OpeningBalances.deferred_shortfall",
        ),
    ],
)
def test_an_invalid_value_is_rejected_with_its_field(
    name: str, value: object, field: str
) -> None:
    """Each collection names its own field; hours must be in day order."""
    with pytest.raises(InvalidInputError) as info:
        _balances(**{name: value})

    assert info.value.field == field


def test_a_list_of_each_collection_is_kept_as_a_tuple() -> None:
    """Lists given for the collections are stored as tuples of their items.

    The 2025 regional balance of 9.00 is carried; the recovery of 2025 has
    8 installments, 3 posted; the TFR quota of 2026 is 25.00; the hours of
    2 February 2026 are 4.00.
    """
    obligation = SurtaxObligation.open(
        SurtaxComponent.REGIONAL_BALANCE, 2025, "I452", Decimal(9)
    )
    recovery = RecoveryObligation(tax_year=2025, plan=_PLAN)
    balances = _balances(
        recoveries=[recovery],
        surtax_obligations=[obligation],
        tfr_quotas=[TfrQuotaYtd(2026, Decimal("25.00"))],
        entry_absence_hours=[(date(2026, 2, 2), Decimal("4.00"))],
    )

    assert balances.recoveries == (recovery,)
    assert balances.surtax_obligations == (obligation,)
    assert balances.tfr_quotas == (TfrQuotaYtd(2026, Decimal("25.00")),)
    assert balances.entry_absence_hours == ((date(2026, 2, 2), Decimal("4.00")),)


def test_duplicate_bases_preserve_the_underlying_error_field() -> None:
    """The accrual state requires one INPS base per competence year."""
    with pytest.raises(InvalidInputError) as info:
        _balances(inps_bases=(_BASES[0], _BASES[0]))

    assert info.value.field == "EmploymentAccrualState.inps_bases"
    assert info.value.feature == "opening_balances"


def test_recovery_above_recognized_is_wrapped_without_a_field() -> None:
    """A credit cannot be recovered before it was recognized."""
    with pytest.raises(InvalidInputError) as info:
        _balances(trattamento_recovered=Decimal(1))

    assert info.value.field is None
    assert info.value.feature == "opening_balances"
    assert isinstance(info.value.__cause__, ValueError)
    assert str(info.value) == str(info.value.__cause__)


def test_totals_without_payments_identify_the_missing_payments() -> None:
    """A positive gross total needs the payments that produced it."""
    with pytest.raises(InvalidInputError) as info:
        _balances(gross=Decimal(1))

    assert info.value.field == "OpeningBalances.payments"
    assert info.value.feature == "opening_balances"
    assert str(info.value) == (
        "OpeningBalances totals need the payments that produced them: "
        "list them in payments"
    )


def test_absent_tfr_quotas_stay_unknown() -> None:
    """Without the TFR quotas the balances say None, not an empty tuple."""
    assert _balances().tfr_quotas is None


@pytest.mark.parametrize("tax_year", [2024, 2026])
def test_a_deferral_of_another_conguaglio_names_its_field(tax_year: int) -> None:
    """Only the conguaglio of 2025 defers IRPEF to 2026: the field is named."""
    deferred = DeferredShortfall(
        tax_year=tax_year,
        signed_on=date(tax_year, 12, 10),
        deferred_from=date(tax_year, 12, 1),
        irpef=Decimal("300.00"),
    )

    with pytest.raises(InvalidInputError) as info:
        _balances(deferred_shortfall=deferred)

    assert info.value.field == "OpeningBalances.deferred_shortfall"
