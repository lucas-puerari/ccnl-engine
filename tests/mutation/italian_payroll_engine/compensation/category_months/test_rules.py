"""Edilizia PMI Confapi ANIEM: 13 payments for the operai, 14 for the impiegati.

Art. 64 (text of 15 April 2025, p. 95): "Per l'anzianità di servizio
maturata dal 1º luglio al 30 giugno dell'anno successivo è dovuto
all'impiegato non in prova un premio annuo nella misura di una mensilità".
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import (
    subsector_months,
    with_category_months,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.working_time.subsector.models import SubsectorRules

if TYPE_CHECKING:
    from decimal import Decimal

_ID = "edilizia-pmi-confapi-aniem"
_JUNE = date(2026, 6, 1)


def _months(category: WorkerCategory | None) -> Decimal:
    ccnl = with_category_months(load_ccnl(_ID), category)
    return ccnl.parameters.additional_months.value_at(_JUNE)


def test_the_impiegati_and_quadri_have_fourteen_payments() -> None:
    """Tredicesima and premio annuo."""
    assert _months(WorkerCategory.IMPIEGATO) == 14
    assert _months(WorkerCategory.QUADRO) == 14


def test_the_operai_take_twelve() -> None:
    """The gratifica of the operai is accrued with the Edilcassa (Art. 18).

    A run that states no category takes the 14 of the impiegati.
    """
    assert _months(WorkerCategory.OPERAIO) == 12
    assert _months(None) == 14


def test_unstated_sector_uses_its_default_monthly_payments() -> None:
    """The controlled default sector pays 12 months; without work rules keep 14."""
    ccnl = load_ccnl(_ID)
    work = ccnl.work_rules
    assert work is not None
    monthly = ccnl.parameters.additional_months_by_category[WorkerCategory.OPERAIO]
    configured = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "subsector_rules": {"": SubsectorRules(additional_months=monthly)}
                }
            ),
        }
    )
    assert (
        subsector_months(configured, None).parameters.additional_months.value_at(_JUNE)
        == 12
    )
    assert subsector_months(configured, "other") is configured
    absent = ccnl.model_copy(update={"work_rules": None})
    assert subsector_months(absent, None) is absent


def test_the_premio_annuo_of_a_full_year_is_a_monthly_pay() -> None:
    """Hired in 2024: the June 2026 fourteenth pays the whole month."""
    hired = date(2024, 1, 1)
    employment = Employment(
        ccnl_id=_ID,
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
    )
    engine = PayrollEngine.bundled()
    employer = EmployerProfile(headcount=Headcount(10))

    def _base(run: PayrollRun) -> Decimal:
        result = engine.calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, 6, 27),
                employment=employment,
                employer=employer,
            )
        )
        return next(i.amount for i in result.pay_items if i.item_id.startswith("base"))

    assert _base(PayrollRun.fourteenth(2026, 6)) == _base(PayrollRun.regular(2026, 6))
