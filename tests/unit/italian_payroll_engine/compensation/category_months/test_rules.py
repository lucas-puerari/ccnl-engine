"""Edilizia PMI Confapi ANIEM: 13 payments for the operai, 14 for the impiegati.

Art. 64 (text of 15 April 2025, p. 95): "Per l'anzianità di servizio
maturata dal 1º luglio al 30 giugno dell'anno successivo è dovuto
all'impiegato non in prova un premio annuo nella misura di una mensilità".
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import (
    subsector_months,
    with_category_months,
)
from italian_payroll_engine.inputs import (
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


def test_the_size_of_the_employer_sets_the_payments_of_its_subsector() -> None:
    """Alimentari, olio e margarina, point 19 (p. 281): 35%, 50% and a whole one."""
    ccnl = load_ccnl("alimentari-federalimentare")

    def months(headcount: int | None, subsector: str | None = "olio_margarina") -> str:
        own = subsector_months(ccnl, subsector, headcount)
        return str(own.parameters.additional_months.value_at(_JUNE))

    assert [months(n) for n in (10, 11, 40, 41)] == ["13.35", "13.5", "13.5", "14"]
    assert months(None) == months(5, "carni") == months(5, None) == "14"
