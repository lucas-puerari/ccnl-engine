"""Imported progressive totals land in their own account of the opening state."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.balance.opening.services import opening_state
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.severance.provision.models import TfrQuotaYtd

_JUNE = PayrollRunId(2026, 6, RunKind.REGULAR)

#: Every amount holds its own value, so a total left at its default is seen.
_TOTALS: dict[str, object] = {
    "payments": (PaymentId.parse("2026-06-regular@2026-06-27"),),
    "inps_bases": (InpsBaseYtd(2026, Decimal("100.00"), Decimal(0)),),
    "recoveries": (),
    "surtax_obligations": (),
    "gross": Decimal("100.01"),
    "taxable": Decimal("90.02"),
    "inps_employee": Decimal("9.03"),
    "pension_deducted": Decimal("1.04"),
    "renewal_taxed": Decimal("2.05"),
    "nurse_overtime_taxed": Decimal("3.06"),
    "irpef_withheld": Decimal("11.07"),
    "surtax_withheld": Decimal("4.08"),
    "municipal_advance_withheld": Decimal("3.09"),
    "regional_settled": Decimal("5.10"),
    "municipal_settled": Decimal("6.11"),
    "fringe_value": Decimal("7.12"),
    "fringe_taxed": Decimal("5.13"),
    "pdr": Decimal("8.14"),
    "trattamento_recognized": Decimal("12.15"),
    "trattamento_recovered": Decimal("2.16"),
    "trattamento_due": Decimal("13.17"),
    "trattamento_reason": "full_amount",
    "somma_esente_recognized": Decimal("14.18"),
    "somma_esente_recovered": Decimal("1.19"),
    "somma_esente_due": Decimal("15.20"),
    "somma_esente_reason": "income_above_threshold",
    "ulteriore_recognized": Decimal("16.21"),
    "ulteriore_recovered": Decimal("2.22"),
    "ulteriore_due": Decimal("17.23"),
    "ulteriore_reason": "share_recognized",
    "irpef_shortfall": Decimal("18.24"),
    "surtax_shortfall": Decimal("19.25"),
    "credit_recovery_shortfall": Decimal("20.26"),
    "work_time_regime_used": Decimal("21.27"),
}


def _balances(**overrides: object) -> OpeningBalances:
    """Return the balances of June 2026 with ``overrides`` replacing totals.

    Returns:
        The validated balances of tax year 2026.
    """
    return OpeningBalances(
        tax_year=2026,
        **(_TOTALS | overrides),  # type: ignore[arg-type]
    )


def test_imports_the_hours_the_tfr_and_the_known_sickness() -> None:
    """Hours, TFR quotas and a known sickness start reach the accrual.

    The entry absence of 4.00 hours on 2 February 2026 and the TFR quota of
    2026 are kept as given; the sickness is known from 1 March 2026.
    """
    balances = _balances(
        entry_absence_hours=((date(2026, 2, 2), Decimal("4.00")),),
        tfr_quotas=(TfrQuotaYtd(2026, Decimal("25.00")),),
        sickness_known_from=date(2026, 3, 1),
    )

    accrual = opening_state(balances).accrual

    assert accrual.entry_absence_hours == ((date(2026, 2, 2), Decimal("4.00")),)
    assert accrual.tfr_quotas == (TfrQuotaYtd(2026, Decimal("25.00")),)
    assert accrual.sickness_known_from == date(2026, 3, 1)


def test_sickness_is_known_from_january_when_not_stated() -> None:
    """Without a stated day, the sickness of 2026 is known from 1 January 2026."""
    accrual = opening_state(_balances(sickness_known_from=None)).accrual

    assert accrual.sickness_known_from == date(2026, 1, 1)


def test_imports_the_payments_spells_and_the_pay_totals() -> None:
    """Payments, spells, earnings, fringe benefits and tax reach their accounts.

    One spell of 1 January to 30 June 2026; every amount is the one of
    ``_TOTALS``.
    """
    spell = EmploymentSpell(date(2026, 1, 1), date(2026, 6, 30), fixed_term=False)
    state = opening_state(_balances(employment_spells=(spell,)))

    cash = state.cash
    assert cash.payments == (PaymentId(_JUNE, date(2026, 6, 27)),)
    assert cash.employment_spells == (spell,)
    assert cash.earnings.gross == Decimal("100.01")
    assert cash.earnings.taxable == Decimal("90.02")
    assert cash.earnings.renewal_taxed == Decimal("2.05")
    assert cash.fringe.taxed == Decimal("5.13")
    assert cash.fringe.pdr == Decimal("8.14")
    assert cash.tax.surtax == Decimal("4.08")
    assert cash.tax.municipal_advance == Decimal("3.09")
    assert cash.tax.regional_settled == Decimal("5.10")


def test_imports_the_recognized_recovered_due_and_reason_of_each_credit() -> None:
    """Trattamento, somma esente and ulteriore detrazione keep their four fields.

    The amounts of ``_TOTALS``: each account holds its recognized and its
    recovered amount, the annual due and the reason of that due.
    """
    cash = opening_state(_balances()).cash

    assert cash.trattamento.recognized == Decimal("12.15")
    assert cash.trattamento.recovered == Decimal("2.16")
    assert cash.trattamento.due == Decimal("13.17")
    assert cash.trattamento.reason == "full_amount"
    assert cash.somma_esente.recognized == Decimal("14.18")
    assert cash.somma_esente.recovered == Decimal("1.19")
    assert cash.somma_esente.due == Decimal("15.20")
    assert cash.somma_esente.reason == "income_above_threshold"
    assert cash.ulteriore_detrazione.recognized == Decimal("16.21")
    assert cash.ulteriore_detrazione.recovered == Decimal("2.22")
    assert cash.ulteriore_detrazione.due == Decimal("17.23")
    assert cash.ulteriore_detrazione.reason == "share_recognized"


def test_imports_the_shortfalls_and_the_regime_used() -> None:
    """Surtax and credit recovery shortfalls, and the regime cap used."""
    cash = opening_state(_balances()).cash

    assert cash.shortfall.surtax == Decimal("19.25")
    assert cash.shortfall.credit_recovery == Decimal("20.26")
    assert cash.shortfall.irpef == Decimal("18.24")
    assert cash.work_time_regime.used == Decimal("21.27")
