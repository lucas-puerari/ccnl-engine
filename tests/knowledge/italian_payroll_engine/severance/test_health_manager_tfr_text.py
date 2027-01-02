"""The fixed pay of the health managers is in the TFR base.

CCNL integrativo of 10 February 2004, art. 34 c. 1 (Area IV PDF p. 25, Area III
PDF p. 23): the base holds the tabellare, the position pay at the national
minimum, the medical specificity, the exclusivity and the complex-structure
allowance. INPDAP notes 31 and 32 of 5 November 2008, p. 3, list the same.
The health specificity of 2024 has "la medesima natura" (art. 66 c. 1, p. 101).

March 2026, in EUR, with 3,846.60 of tabellare and 38.47 of advance:
- physician, professional post, 18 years of service: + 728.15 + 522.92
  + 1,353.78 = 6,489.92; 6.91% is 448.45;
- surgeon heading a complex structure: + 728.15 + 1,654.31 + 1,804.70
  + 858.23 = 8,930.46; 6.91% is 617.09;
- health manager, professional post: + 124.19 + 522.92 + 1,315.07
  = 5,847.25; 6.91% is 404.04;
- the same post in the health professions, without exclusivity: 4,532.18;
  6.91% is 313.17.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    PublicEndOfService,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"

pytestmark = pytest.mark.census(
    "dirigenza-sanitaria-medico-veterinaria-aran",
    "dirigenza-sanitaria-area-sanita-aran",
)


def _march(
    agreement: str, roles: set[str], *elements: IndividualElement
) -> PeriodResult:
    return commercio_run(
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        employment_period=EmploymentPeriod(date(2008, 1, 1)),
        roles=frozenset(roles),
        individual_elements=elements,
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )


def _tfr(result: PeriodResult) -> tuple[object, object]:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"], decision.inputs["quota"]


@pytest.mark.parametrize(
    ("agreement", "roles", "base", "quota"),
    [
        pytest.param(
            _MEDICAL, {"incarico_professionale"}, "6489.92", "448.45", id="physician"
        ),
        pytest.param(
            _MEDICAL,
            {"direttore_sc", "incarico_sc_chirurgica"},
            "8930.46",
            "617.09",
            id="surgical-director",
        ),
        pytest.param(
            _HEALTH, {"incarico_professionale"}, "5847.25", "404.04", id="health"
        ),
        pytest.param(
            _HEALTH,
            {"incarico_professionale", "professioni_sanitarie"},
            "4532.18",
            "313.17",
            id="health-professions",
        ),
    ],
)
def test_fixed_pay_is_in_the_tfr_base(
    agreement: str, roles: set[str], base: str, quota: str
) -> None:
    """Add the elements of art. 34 c. 1; 6.91% of them is the monthly quota."""
    assert _tfr(_march(agreement, roles)) == (Decimal(base), Decimal(quota))


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_guaranteed_variable_position_is_outside_the_tfr_base(agreement: str) -> None:
    """Art. 17 c. 4 (CCNL of 27 February 2026, p. 24): the top-up is variable.

    18 years in a professional post guarantee 7,600 / 13 = 584.62, so 61.70
    above the fixed 522.92. Art. 34 c. 1 lett. f) counts the national minimum
    only: neither the 61.70 nor the 300.00 set by the employer, which absorbs
    it, changes the base.
    """
    post = {"incarico_professionale"}
    top_up = _march(agreement, post)
    variable = _march(
        agreement,
        post,
        IndividualElement("posizione_variabile", Decimal(300), tfr_relevant=False),
    )
    assert Decimal("61.70") in {i.amount for i in top_up.pay_items}
    assert Decimal("61.70") not in {i.amount for i in variable.pay_items}
    assert _tfr(top_up) == _tfr(variable)
