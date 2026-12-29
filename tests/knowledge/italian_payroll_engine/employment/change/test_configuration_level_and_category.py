"""A change of level inside a month and a change of category, priced by hand.

Expected values come from the signed tables and the INPS rates, not from
the engine:

- Commercio (Ipotesi di accordo 22 marzo 2024, tables pp. 64-65, from 1
  November 2025): paga base 1,257.46 at the 4th level and 1,453.94 at the
  3rd, contingenza 524.22 and 527.90; terzo elemento nazionale 2.07 at
  both (Testo Unico 30 luglio 2019 art. 199).  A day is 1/26 of the month
  (by_26: Mondays to Saturdays).
- Federmeccanica C3, 2,158.26 a month from June 2025 to May 2026 (Verbale
  di incontro 12 giugno 2025, minimi giugno 2025, p. 1: "C3 2.158,26"),
  the INPS base to the whole euro 2,158.  Industria of 16 to 50
  employees (INPS rate tables, 2026): worker 9.19% IVS + 0.30% CIGS =
  9.49%; employer of an operaio 31.28% (IVS 23.81, CUAF 0.68, NASpI 1.31,
  formazione continua 0.30, CIGO 1.70, CIGS 0.60, Fondo di garanzia TFR
  0.20, maternita 0.46, malattia 2.22), of an impiegato the same less the
  malattia, which INPS charges for the operai only: 29.06%.  INPS charges
  one contribution at the whole rate, rounded once (UniEmens
  <Contributo>); the employer pays it less the worker share.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from functools import cache

import pytest

from italian_payroll_engine import CompetenceYearResult, PayrollEngine, PeriodResult
from italian_payroll_engine.inputs import EmploymentChange, WorkerCategory
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    federmeccanica_c3,
    year,
)

_ENGINE = PayrollEngine.bundled()
_D = Decimal


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(_D("0.01"), rounding=ROUND_HALF_UP)


def _run(result: CompetenceYearResult, run_id: str) -> PeriodResult:
    (found,) = (r for r in result.period_results if r.run and r.run.run_id == run_id)
    return found


def _items(result: PeriodResult, run_id: str) -> dict[str, Decimal]:
    return {
        i.item_id.removesuffix(f"_{run_id}"): i.amount
        for i in result.pay_items
        if i.kind in {"base_salary_earning", "fixed_allowance_earning"}
    }


@cache
def _promoted_on_16_march() -> CompetenceYearResult:
    return _ENGINE.calculate_competence_year(
        year(
            commercio_l4(),
            changes=(EmploymentChange(date(2026, 3, 16), level_code="3"),),
        )
    )


@pytest.mark.census("commercio-confcommercio")
def test_a_promotion_on_16_march_pays_each_level_for_its_days() -> None:
    """March 2026 has 26 days Monday to Saturday, 14 of them from Monday 16.

    Each element is paid 12/26 at the 4th level and 14/26 at the 3rd,
    rounded apart: paga base 1,257.46 x 12 / 26 = 580.37 and 1,453.94 x
    14 / 26 = 782.89; contingenza 524.22 x 12 / 26 = 241.95 and 527.90 x
    14 / 26 = 284.25; the terzo elemento is 2.07 on both sides.
    """
    march = _run(_promoted_on_16_march(), "2026-03-regular")

    old, new = _D(12) / _D(26), _D(14) / _D(26)
    base = _cent(_D("1257.46") * old) + _cent(_D("1453.94") * new)
    contingenza = _cent(_D("524.22") * old) + _cent(_D("527.90") * new)
    assert (base, contingenza) == (_D("1363.26"), _D("526.20"))
    assert _items(march, "2026-03-regular") == {
        "base_salary": base,
        "allowance_CONTINGENZA_EDR": contingenza,
        "allowance_TERZO_ELEMENTO_NAZIONALE": _D("2.07"),
    }
    assert march.period_gross == base + contingenza + _D("2.07")
    assert march.blockers == ()


@pytest.mark.census("commercio-confcommercio")
def test_the_months_around_the_promotion_pay_one_level_each() -> None:
    """February is the whole 4th level, April the whole 3rd."""
    result = _promoted_on_16_march()

    assert _run(result, "2026-02-regular").period_gross == (
        _D("1257.46") + _D("524.22") + _D("2.07")
    )
    assert _run(result, "2026-04-regular").period_gross == (
        _D("1453.94") + _D("527.90") + _D("2.07")
    )


@cache
def _impiegato_from_march() -> CompetenceYearResult:
    return _ENGINE.calculate_competence_year(
        year(
            federmeccanica_c3(WorkerCategory.OPERAIO),
            changes=(
                EmploymentChange(date(2026, 3, 1), category=WorkerCategory.IMPIEGATO),
            ),
        )
    )


def _shares(base: Decimal, employer_rate: Decimal) -> tuple[Decimal, Decimal]:
    worker = _cent(base * _D("0.0949"))
    return worker, _cent(base * (_D("0.0949") + employer_rate)) - worker


def test_the_operaio_months_pay_the_malattia_rate() -> None:
    """February as operaio: 2,158 x 40.77% = 879.82, less 204.79 = 675.03."""
    february = _run(_impiegato_from_march(), "2026-02-regular")

    worker, employer = _shares(_D(2158), _D("0.3128"))
    assert (worker, employer) == (_D("204.79"), _D("675.03"))
    assert february.period_gross == _D("2158.26")
    assert february.contribution_breakdown.employee == worker
    assert february.contribution_breakdown.employer == employer
    assert february.blockers == ()


def test_the_impiegato_months_drop_the_malattia_rate() -> None:
    """March as impiegato: 2,158 x 38.55% = 831.91, less 204.79 = 627.12.

    The pay is the same (Federmeccanica has one table for both
    categories); only the employer rate changes, by the 2.22% malattia.
    """
    march = _run(_impiegato_from_march(), "2026-03-regular")

    worker, employer = _shares(_D(2158), _D("0.2906"))
    assert (worker, employer) == (_D("204.79"), _D("627.12"))
    assert march.period_gross == _D("2158.26")
    assert march.contribution_breakdown.employee == worker
    assert march.contribution_breakdown.employer == employer
    assert march.blockers == ()
