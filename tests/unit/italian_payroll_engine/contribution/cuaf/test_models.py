"""CUAF exemption of the land reclamation consortia (INPS circ. 104/2023 2.c).

Consorzi di bonifica SNEBI, FPLD staff: the employer rate holds the CUAF at
0.68%, 13.60 of employer cost on a base of 2,000.00.  An exempt consortium
pays it less; one that states nothing pays it, with a missing fact.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.contribution.cuaf.models import (
    CuafExemption,
    with_cuaf_exemption,
)
from italian_payroll_engine.contribution.rate.models import InpsRates
from italian_payroll_engine.employment.category.models import WorkerCategory


def _rates(**changes: object) -> InpsRates:
    fields: dict[str, object] = {
        "employee_rate": Decimal("0.0919"),
        "employee_ivs_rate": Decimal("0.0919"),
        "employer_rate": Decimal("0.2898"),
        "employer_ivs_rate": Decimal("0.2381"),
        "ceiling": None,
        "employer_rate_by_category": {WorkerCategory.IMPIEGATO: Decimal("0.2676")},
        "cuaf_exemption": CuafExemption(rate=Decimal("0.0068")),
    }
    return InpsRates.model_validate({**fields, **changes})


def test_an_exempt_employer_drops_the_cuaf_from_every_rate() -> None:
    """Employer and category rates lose 0.68%; the worker's do not change."""
    rates = with_cuaf_exemption(_rates(), exempt=True)
    assert rates.employer_rate == Decimal("0.2830")
    assert rates.employer_rate_by_category == {
        WorkerCategory.IMPIEGATO: Decimal("0.2608")
    }
    assert rates.employee_rate == Decimal("0.0919")
    assert rates.cuaf_exemption_open is False
    liable = _rates().employer_rate
    assert (liable - rates.employer_rate) * Decimal("2000.00") == Decimal("13.60")


def test_a_liable_employer_keeps_the_rates() -> None:
    """Not exempt, or a sector without the exemption: nothing changes."""
    assert with_cuaf_exemption(_rates(), exempt=False) == _rates()
    without = _rates(cuaf_exemption=None)
    assert with_cuaf_exemption(without, exempt=True) == without
    assert with_cuaf_exemption(without, exempt=None) == without


def test_an_unknown_exemption_charges_and_flags() -> None:
    """The CUAF is charged and the rates are flagged for the issue."""
    rates = with_cuaf_exemption(_rates(), exempt=None)
    assert rates.employer_rate == Decimal("0.2898")
    assert rates.cuaf_exemption_open is True
