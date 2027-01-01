"""Tests for OpeningBalances: validated totals of a previous provider."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.obligation.models import (
    RecoveryObligation,
)
from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.severance.provision.models import TfrQuotaYtd
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall

_PLAN = RecoveryPlan(
    kind="trattamento_integrativo",
    original_amount=Decimal(160),
    installment_amount=Decimal(20),
    installments_total=8,
    installments_posted=3,
)


@pytest.mark.parametrize(
    "value", [Decimal(-1), Decimal("NaN"), Decimal("Infinity")], ids=str
)
def test_rejects_an_amount_that_is_not_a_non_negative_number(value: Decimal) -> None:
    """Negative and non-finite amounts are rejected, naming the field."""
    with pytest.raises(
        InvalidInputError, match=r"OpeningBalances\.gross must be a finite Decimal >= 0"
    ) as info:
        OpeningBalances(
            tax_year=2026,
            gross=value,
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
        )

    assert info.value.feature == "opening_balances"


def test_rejects_an_amount_finer_than_a_cent() -> None:
    """Amounts are in EUR with at most two decimals."""
    with pytest.raises(InvalidInputError, match="at most two decimals"):
        OpeningBalances(
            tax_year=2026,
            taxable=Decimal("0.001"),
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
        )


def test_rejects_inconsistent_totals_as_invalid_input() -> None:
    """More trattamento recovered than recognized is not a valid state."""
    with pytest.raises(InvalidInputError, match="recovered") as info:
        OpeningBalances(
            tax_year=2026,
            trattamento_recovered=Decimal(10),
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
        )

    assert info.value.feature == "opening_balances"


def test_rejects_a_recovery_opened_after_the_tax_year() -> None:
    """A recovery cannot originate after the year of the balances."""
    with pytest.raises(InvalidInputError, match="opened in 2027"):
        OpeningBalances(
            tax_year=2026,
            recoveries=(RecoveryObligation(tax_year=2027, plan=_PLAN),),
            inps_bases=(),
            surtax_obligations=(),
        )


def test_rejects_a_reason_that_is_not_a_code() -> None:
    """A reason is a lower snake case code, as on the engine's own accounts."""
    with pytest.raises(InvalidInputError, match="lower snake case"):
        OpeningBalances(
            tax_year=2026,
            trattamento_reason="Full amount",
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
        )


def test_rejects_a_known_sickness_day_that_is_not_a_date() -> None:
    """The first day of the known sickness is a date."""
    with pytest.raises(InvalidInputError, match="sickness_known_from"):
        OpeningBalances(
            tax_year=2026,
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
            sickness_known_from="2025-01-01",  # type: ignore[arg-type]
        )


def test_rejects_surtax_of_the_conguaglio_of_the_tax_year() -> None:
    """Surtax the 2026 conguaglio determines cannot open 2026."""
    late = SurtaxObligation.open(
        SurtaxComponent.MUNICIPAL_ADVANCE, 2026, "I452", Decimal(9)
    )
    with pytest.raises(InvalidInputError, match="year before 2026"):
        OpeningBalances(
            tax_year=2026, surtax_obligations=(late,), inps_bases=(), recoveries=()
        )


def _deferred(tax_year: int) -> DeferredShortfall:
    return DeferredShortfall(
        tax_year=tax_year,
        signed_on=date(tax_year, 12, 10),
        deferred_from=date(tax_year, 12, 1),
        irpef=Decimal("300.00"),
    )


@pytest.mark.parametrize("tax_year", [2024, 2026])
def test_rejects_a_deferral_of_another_conguaglio(tax_year: int) -> None:
    """Only the conguaglio of 2025 defers IRPEF to 2026."""
    with pytest.raises(InvalidInputError, match="deferred_shortfall"):
        OpeningBalances(
            tax_year=2026,
            deferred_shortfall=_deferred(tax_year),
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
        )


@pytest.mark.parametrize(
    ("payments", "field"),
    [
        (("2026-06-regular@2026-06-27",), "OpeningBalances.payments[0]"),
        (
            (
                PaymentId.parse("2026-06-regular@2026-06-27"),
                PaymentId.parse("2026-06-regular@2026-06-28"),
            ),
            "TaxCashState.payments",
        ),
        (
            (PaymentId.parse("2026-12-regular@2027-01-13"),),
            "TaxCashState.payments",
        ),
    ],
)
def test_rejects_payments_that_do_not_fit_the_tax_year(
    payments: tuple[object, ...], field: str
) -> None:
    """A payment id is typed, paid once and of the tax year of the totals."""
    with pytest.raises(InvalidInputError) as info:
        OpeningBalances(
            tax_year=2026,
            payments=payments,  # type: ignore[arg-type]
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
        )

    assert info.value.field == field
    assert info.value.feature == "opening_balances"


def test_rejects_totals_without_the_payments_that_produced_them() -> None:
    """Totals of unidentified payments could be computed again: rejected."""
    with pytest.raises(InvalidInputError, match="need the payments") as info:
        OpeningBalances(
            tax_year=2026,
            gross=Decimal("100.00"),
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
        )

    assert info.value.field == "OpeningBalances.payments"


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        (
            {"competence_runs": ("2026-01-regular",)},
            "OpeningBalances.competence_runs[0]",
        ),
        ({"inps_bases": (Decimal(1),)}, "OpeningBalances.inps_bases[0]"),
    ],
)
def test_rejects_collections_of_the_wrong_elements(
    kwargs: dict[str, object], field: str
) -> None:
    """Every element of an imported collection is typed."""
    required: dict[str, object] = {
        "inps_bases": (),
        "recoveries": (),
        "surtax_obligations": (),
    }
    with pytest.raises(InvalidInputError) as info:
        OpeningBalances(tax_year=2026, **(required | kwargs))  # type: ignore[arg-type]

    assert info.value.field == field


@pytest.mark.parametrize(
    "closed",
    [
        {"payments": (PaymentId.parse("2026-06-regular@2026-06-27"),)},
        {"competence_runs": (PayrollRunId(2025, 11, RunKind.REGULAR),)},
    ],
    ids=["payment", "competence_run"],
)
def test_rejects_a_closed_run_without_the_inps_base_of_its_year(
    closed: dict[str, object],
) -> None:
    """A run closed by the previous provider needs the base of its year."""
    with pytest.raises(InvalidInputError, match="no base for the competence") as info:
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2024),),
            recoveries=(),
            surtax_obligations=(),
            **closed,  # type: ignore[arg-type]
        )

    assert info.value.field == "OpeningBalances.inps_bases"


def test_the_carried_obligations_and_bases_have_no_default() -> None:
    """What the previous provider determined is stated, () when nothing."""
    with pytest.raises(TypeError, match=r"inps_bases.*recoveries.*surtax_obligations"):
        OpeningBalances(tax_year=2026)  # type: ignore[call-arg]


_BASES = (InpsBaseYtd(2026, Decimal("100.00"), Decimal(0)),)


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
