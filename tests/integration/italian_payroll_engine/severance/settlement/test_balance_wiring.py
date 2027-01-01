"""Synthetic settlements with carried balances, missing facts, and special terms."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    InpsBaseYtd,
    OpeningBalances,
    PensionFundEnrolment,
    TfrFundBalance,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.models import PayrollRun, RunKind
from tests.integration.italian_payroll_engine.severance.settlement.test_services_wiring import (  # noqa: E501
    _ledger,
    _run,
    _settlement,
)


@pytest.mark.parametrize("treasury", [True, None])
def test_the_employer_pays_the_share_of_the_fondo_tesoreria(
    treasury: bool | None,
) -> None:
    """INPS circ. 70/2007 par. 7.1: the employer pays the whole TFR.

    "La liquidazione delle prestazioni viene effettuata integralmente dal
    datore di lavoro, anche per la quota parte di competenza del Fondo":
    the settlement and its tax are those of a TFR held by the employer,
    whether the TFR goes to the Fondo Tesoreria or that is not stated.
    """
    held = _settlement(_run())
    treasury_run = _settlement(_run(tfr_treasury_fund=treasury))

    assert [(d.status, d.amount) for d in treasury_run] == [
        (d.status, d.amount) for d in held
    ]


def test_a_hire_of_the_year_counts_its_quotas_from_its_month() -> None:
    """Hired 1 March, left 31 March: no month before it to close."""
    result = _run(
        3,
        employment_period=EmploymentPeriod(date(2026, 3, 1), date(2026, 3, 31)),
        tfr_fund=None,
        events=(TerminationTFREvent(date(2026, 3, 31)),),
    )
    (due, _) = _settlement(result)

    assert due.reason_code != "required_fact_missing"
    assert due.inputs["quotas_before_run"] == Decimal(0)


def test_a_fixed_term_of_up_to_two_years_takes_the_tax_deduction() -> None:
    """Art. 19 c. 1-ter TUIR: 61.97 a year, by the month: 20 months, 103.28.

    Lire 120,000 at 1,936.27 lire a euro is 61.97; from 1 June 2024 to 31
    January 2026 are 20 months of service: 61.97 * 20 / 12 = 103.283.
    """
    period = EmploymentPeriod(date(2024, 6, 1), date(2026, 1, 31))
    fixed = _settlement(_run(employment_period=period, contract_type=FixedTerm()))
    open_ended = _settlement(_run(employment_period=period))

    assert fixed[1].inputs["fixed_term_deduction"] == Decimal("103.28")
    assert open_ended[1].inputs["fixed_term_deduction"] == Decimal(0)
    assert fixed[1].amount is not None
    assert open_ended[1].amount is not None
    assert open_ended[1].amount - fixed[1].amount == Decimal("103.28")


def test_a_month_of_the_year_not_closed_leaves_the_quotas_unknown() -> None:
    """A March termination opened without January and February runs."""
    result = _run(
        3,
        employment_period=EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 31)),
        events=(TerminationTFREvent(date(2026, 3, 31)),),
    )
    (due, _) = _settlement(result)
    assert due.reason_code == "required_fact_missing"
    assert any(i.fact == "tfr_quotas" for i in result.issues)


def test_a_tfr_paid_to_a_pension_fund_is_not_computed() -> None:
    """Art. 19 c. 1 adds the sums of the pension fund to the reference income."""
    result = _run(
        pension_fund=PensionFundEnrolment("COMETA", Decimal("0.012"), tfr_to_fund=True)
    )
    (due, _) = _settlement(result)
    assert due.reason_code == "pension_fund_tfr"


@pytest.mark.parametrize(
    ("kwargs", "tax_reason", "fact"),
    [
        (
            {"tfr_fund": TfrFundBalance(2025, Decimal("100.00"))},
            "required_fact_missing",
            "revaluations",
        ),
        (
            {"tfr_fund": TfrFundBalance(2025, Decimal("100.00"), Decimal(0))},
            "required_fact_missing",
            "advances",
        ),
        (
            {
                "tfr_fund": TfrFundBalance(
                    2025, Decimal("100.00"), Decimal(0), Decimal("50.00")
                )
            },
            "required_fact_missing",
            "advances_taxable",
        ),
        (
            {
                "tfr_fund": TfrFundBalance(
                    2025,
                    Decimal("100.00"),
                    Decimal(0),
                    Decimal("50.00"),
                    advances_taxable=Decimal("50.00"),
                )
            },
            "required_fact_missing",
            "advances_taxable",
        ),
        # Hired in 1995: the TFR accrued up to 31 December 2000 keeps the
        # rules before D.Lgs. 47/2000 (art. 11 c. 1), which are not modelled.
        (
            {
                "employment_period": EmploymentPeriod(
                    date(1995, 3, 1), date(2026, 1, 31)
                ),
                "tfr_fund": TfrFundBalance(
                    2025, Decimal("40000.00"), Decimal(0), Decimal(0)
                ),
            },
            "tfr_before_2001_not_modelled",
            None,
        ),
    ],
)
def test_a_tax_the_engine_cannot_compute_leaves_the_payout_posted(
    kwargs: dict[str, Any], tax_reason: str, fact: str | None
) -> None:
    """The TFR is posted; its tax is incomplete and not withheld."""
    result = _run(**kwargs)
    due, separate = _settlement(result)
    assert due.amount is not None
    assert (separate.status, separate.reason_code, separate.amount) == (
        CalculationStatus.INCOMPLETE,
        tax_reason,
        None,
    )
    assert _ledger(result, AccountKind.TFR_SETTLEMENT) == due.amount
    assert _ledger(result, AccountKind.SEPARATE_TAX) == Decimal(0)
    if fact is not None:
        assert any(i.fact == fact for i in result.issues)


def test_a_fund_carried_over_into_an_employment_of_the_year_is_paid() -> None:
    """A transfer of undertaking (art. 2112 c.c.) states the fund it carries.

    January revaluation: 3,000.00 x 0.00363025 = 10.89, less 1.85 of tax.
    """
    result = _run(
        employment_period=EmploymentPeriod(date(2026, 1, 10), date(2026, 1, 31)),
        tfr_fund=TfrFundBalance(2025, Decimal("3000.00"), Decimal(0), Decimal(0)),
    )
    due, separate = _settlement(result)
    quota = due.inputs["run_quota"]
    assert isinstance(quota, Decimal)
    assert due.amount == Decimal("3000.00") + quota + Decimal("9.04")
    assert due.reason_code == "tfr_due"
    assert separate.status is CalculationStatus.FINAL


def test_imported_balances_without_quotas_block_only_their_year() -> None:
    """Imported in 2026 without quotas: a 2027 termination knows its own.

    The import leaves the quotas of 2026 unknown; the January 2027 run
    needs none before it, so its payout is computed (2027 has no
    settlement rules, so its tax is not).
    """
    imported = PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(0), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
        )
    )
    accrual = imported.accrual
    result = _run(
        year=2027,
        employment_period=EmploymentPeriod(date(2020, 1, 1), date(2027, 1, 31)),
        tfr_fund=TfrFundBalance(2026, Decimal(0), Decimal(0), Decimal(0)),
        events=(TerminationTFREvent(date(2027, 1, 31)),),
        run=PayrollRun(run_kind=RunKind.TERMINATION, month=1, year=2027),
        opening_state=PeriodState(accrual=accrual),
    )
    (due, _) = _settlement(result)
    assert (accrual.tfr_quotas_known_from, accrual.tfr_quota(2026)) == (2027, None)
    assert (due.status, due.reason_code) == (CalculationStatus.FINAL, "tfr_due")


def test_a_2027_year_of_service_uses_the_new_fixed_term_reduction() -> None:
    """Art. 21 c. 1 and 3: tax on the known fund while revaluation is pending.

    The 172.14 run quota plus the 2,000 opening fund gives taxable 2,172.14.
    The reference is 26,065.68 and tax at 23% is 499.59. Less 61.97 for
    12 months and 51.89 under the implementing decree
    (50 + 20 * 0.0943), that leaves 385.73.
    """
    period = EmploymentPeriod(date(2026, 2, 1), date(2027, 1, 31))
    result = _run(
        year=2027,
        employment_period=period,
        contract_type=FixedTerm(),
        tfr_fund=TfrFundBalance(2026, Decimal(2000), Decimal(0), Decimal(0)),
        events=(TerminationTFREvent(date(2027, 1, 31)),),
        run=PayrollRun(run_kind=RunKind.TERMINATION, month=1, year=2027),
    )
    due, separate = _settlement(result)
    assert due.reason_code == "revaluation_pending"
    assert separate.reason_code == "average_rate"
    assert separate.inputs["reference_income"] == Decimal("26065.68")
    assert separate.inputs["fixed_term_deduction"] == Decimal("61.97")
    assert separate.amount == Decimal("385.73")
    assert separate.source is not None
    assert separate.source.section == "art. 21 c. 1"
