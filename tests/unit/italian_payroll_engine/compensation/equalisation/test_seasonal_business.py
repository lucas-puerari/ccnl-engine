"""The guarantee element of a seasonal business, owed only by an agreement.

Turismo 2024 art. 11 c. 8 and Pubblici esercizi 2018 art. 11 c. 6: the
seasonal businesses keep the seasonal supplement in place of the premio di
risultato, "salvo diverse intese locali".
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.rules import owed_elements
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_TURISMO = "turismo-federalberghi"
_FIPE = "pubblici-esercizi-fipe-angem"
_SEASONAL = {"seasonal_business": "seasonal"}
_CASH = {"guarantee_element": "cash"}


def _owed(ccnl: CCNL, options: dict[str, str], subsector: str | None = None) -> int:
    request = SimpleNamespace(
        period_id=PeriodId(year=2027, month=11),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=SimpleNamespace(
            second_level_premium=False,
            second_level_elements=(),
            options=options,
            subsector=subsector,
        ),
    )
    return len(
        owed_elements(cast("PeriodCalculationRequest", request), ccnl, RunKind.REGULAR)
    )


@pytest.mark.parametrize("ccnl_id", [_TURISMO, _FIPE])
@pytest.mark.parametrize(
    ("options", "owed"),
    [
        ({}, 1),
        ({"seasonal_business": "ordinary"}, 1),
        (_SEASONAL, 0),
        (_SEASONAL | _CASH, 1),
        (_CASH, 1),
    ],
    ids=["unstated", "ordinary", "seasonal", "seasonal-by-agreement", "cash"],
)
def test_a_seasonal_business_owes_it_only_by_agreement(
    ccnl_id: str, options: dict[str, str], owed: int
) -> None:
    """The stated settlement is the agreement the clause leaves room for."""
    assert _owed(load_ccnl(ccnl_id), options) == owed


@pytest.mark.parametrize(
    ("subsector", "owed"),
    [("stabilimenti_balneari", 1), ("alberghi_diurni", 0)],
)
def test_the_beaches_have_no_supplement_in_its_place(subsector: str, owed: int) -> None:
    """Pubblici esercizi art. 240 c. 3 leaves the beaches out of art. 95."""
    assert _owed(load_ccnl(_FIPE), _SEASONAL, subsector) == owed


def test_an_element_without_the_clause_is_owed() -> None:
    """The field unset, a seasonal business owes the element."""
    ccnl = load_ccnl(_TURISMO)
    element = ccnl.parameters.equalisation_element
    assert element is not None
    plain = element.model_copy(update={"local_for_seasonal_business": False})
    parameters = ccnl.parameters.model_copy(update={"equalisation_element": plain})
    assert _owed(ccnl.model_copy(update={"parameters": parameters}), _SEASONAL) == 1


def test_without_a_seasonal_supplement_no_sub_sector_is_apart() -> None:
    """No supplement in the CCNL: every seasonal business is out."""
    ccnl = load_ccnl(_FIPE)
    parameters = ccnl.parameters.model_copy(update={"seasonal_supplement": None})
    changed = ccnl.model_copy(update={"parameters": parameters})
    assert _owed(changed, _SEASONAL, "stabilimenti_balneari") == 0
