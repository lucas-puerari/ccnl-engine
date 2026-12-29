"""The extra months of the worker's category in the year calendar.

Edilizia PMI Confapi ANIEM, Artigianato CNA and Cooperative ANCPL pay their
operai 12 months (the gratifica natalizia and the ferie go to the Cassa
Edile) and their impiegati 14 (``additional_months_by_category``).  The year
plan builds its calendar from the category of the worker, stated or fixed by
the level, as the period does: an operaio has no extra-month run.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine import CompetenceYearPlan, PayrollEngine, TaxYearPlan
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_EXTRA = {"2026-06-fourteenth", "2026-12-thirteenth"}


def _plan(
    ccnl: str, category: WorkerCategory | None, level: str = "3"
) -> CompetenceYearPlan:
    employment = replace(
        commercio_l4(), ccnl_id=ccnl, level_code=level, category=category
    )
    return year(employment)


@pytest.mark.parametrize(
    ("ccnl", "category", "extra"),
    [
        ("edilizia-pmi-confapi-aniem", WorkerCategory.OPERAIO, set()),
        ("edilizia-pmi-confapi-aniem", WorkerCategory.IMPIEGATO, _EXTRA),
        ("edilizia-pmi-confapi-aniem", None, _EXTRA),
        ("edilizia-cooperative-ancpl", WorkerCategory.OPERAIO, set()),
        ("edilizia-cooperative-ancpl", WorkerCategory.IMPIEGATO, _EXTRA),
        ("edilizia-artigianato-cna", WorkerCategory.OPERAIO, set()),
        ("edilizia-artigianato-cna", WorkerCategory.IMPIEGATO, _EXTRA),
        ("edilizia-artigianato-cna", None, _EXTRA),
    ],
)
def test_the_year_calendar_follows_the_category(
    ccnl: str, category: WorkerCategory | None, extra: set[str]
) -> None:
    """Twelve runs for an operaio, fourteen for an impiegato or none stated."""
    plan = _plan(ccnl, category)

    runs = {str(p.run_id) for p in _ENGINE.plan_payments(plan)}

    assert runs & _EXTRA == extra
    assert len(runs) == 12 + len(extra)


def test_an_operaio_is_paid_no_extra_month_in_competence_and_cash() -> None:
    """Neither the competence year nor the tax year pays a thirteenth."""
    plan = _plan("edilizia-pmi-confapi-aniem", WorkerCategory.OPERAIO)

    competence = _ENGINE.calculate_competence_year(plan)
    cash = _ENGINE.calculate_tax_year(TaxYearPlan(2026, (plan,)))

    for result in (competence, cash):
        kinds = {r.run.run_kind.value for r in result.period_results if r.run}
        assert kinds == {"regular"}


def test_an_impiegato_leaving_in_april_has_no_june_fourteenth() -> None:
    """The extra months stop with the employment."""
    plan = _plan("edilizia-pmi-confapi-aniem", WorkerCategory.IMPIEGATO)
    period = EmploymentPeriod(
        date(2025, 1, 1), date(2026, 4, 30), TerminationCause.RESIGNATION, False
    )
    plan = replace(plan, employment=replace(plan.employment, employment_period=period))

    runs = {str(p.run_id) for p in _ENGINE.plan_payments(plan)}

    assert "2026-06-fourteenth" not in runs


def test_a_change_between_categories_paid_differently_is_rejected() -> None:
    """One calendar cannot price an operaio who becomes impiegato in July."""
    plan = _plan("edilizia-pmi-confapi-aniem", WorkerCategory.OPERAIO)
    change = EmploymentChange(date(2026, 7, 1), category=WorkerCategory.IMPIEGATO)
    plan = replace(plan, employment_changes=(change,))

    with pytest.raises(InvalidInputError, match="different number of months"):
        _ENGINE.plan_payments(plan)


def test_a_change_between_categories_paid_alike_is_accepted() -> None:
    """Metalmeccanico pays operai and impiegati 13 months: the change passes."""
    plan = _plan("metalmeccanico-federmeccanica", WorkerCategory.OPERAIO, "C3")
    change = EmploymentChange(date(2026, 7, 1), category=WorkerCategory.IMPIEGATO)
    plan = replace(plan, employment_changes=(change,))

    runs = {str(p.run_id) for p in _ENGINE.plan_payments(plan)}

    assert "2026-12-thirteenth" in runs
