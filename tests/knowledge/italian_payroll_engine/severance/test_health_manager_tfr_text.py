"""The fixed pay of the health managers is in the TFR base.

CCNL integrativo of 10 February 2004, art. 34 c. 1 (Area IV PDF p. 25, Area III
PDF p. 23): the base holds the tabellare, the position pay at the national
minimum, the medical specificity, the exclusivity and the complex-structure
allowance. INPDAP notes 31 and 32 of 5 November 2008, p. 3, list the same.
The health specificity of 2024 has "la medesima natura" (art. 66 c. 1, p. 101).

March 2026, in EUR, with 3,846.60 of tabellare and 38.47 of advance:
- physician, professional post, 18 years of service: + 728.15 + 522.92
  + 61.70 of guaranteed position + 1,353.78 = 6,551.62; 6.91% is 452.72;
- surgeon heading a complex structure: + 728.15 + 1,654.31 + 1,804.70
  + 858.23 = 8,930.46; 6.91% is 617.09;
- health manager, professional post: + 124.19 + 522.92 + 61.70 + 1,315.07
  = 5,908.95; 6.91% is 408.31;
- the same post in the health professions, without exclusivity: 4,593.88;
  6.91% is 317.44.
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
    agreement: str,
    roles: set[str],
    *elements: IndividualElement,
    hired: date = date(2008, 1, 1),
) -> PeriodResult:
    return commercio_run(
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        employment_period=EmploymentPeriod(hired),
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
            _MEDICAL, {"incarico_professionale"}, "6551.62", "452.72", id="physician"
        ),
        pytest.param(
            _MEDICAL,
            {"direttore_sc", "incarico_sc_chirurgica"},
            "8930.46",
            "617.09",
            id="surgical-director",
        ),
        pytest.param(
            _HEALTH, {"incarico_professionale"}, "5908.95", "408.31", id="health"
        ),
        pytest.param(
            _HEALTH,
            {"incarico_professionale", "professioni_sanitarie"},
            "4593.88",
            "317.44",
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
@pytest.mark.parametrize(
    ("post", "hired", "top_up", "quota"),
    [
        pytest.param("incarico_professionale", 2008, "61.70", "4.26", id="post"),
        pytest.param(
            "incarico_professionale_iniziale", 2000, "506.85", "35.02", id="first-post"
        ),
    ],
)
def test_guaranteed_position_is_in_the_tfr_base(
    agreement: str, post: str, hired: int, top_up: str, quota: str
) -> None:
    """Art. 34 c. 1 lett. f) counts the national minimum, its variable part too.

    Art. 17 (CCNL of 27 February 2026, p. 24), 18 years in a professional
    post: 7,600 / 13 = 584.62 less the fixed 522.92 is 61.70, and 6.91% of it
    4.26. Over 20 years in a first post: 9,100 / 13 = 700.00 less 193.15 is
    506.85, and 6.91% of it 35.02. A negative evaluation takes the top-up away.
    """
    start = date(hired, 1, 1)
    base, paid = _tfr(_march(agreement, {post}, hired=start))
    without = _march(agreement, {post, "valutazione_non_positiva"}, hired=start)
    lower, less = _tfr(without)
    assert isinstance(base, Decimal)
    assert isinstance(lower, Decimal)
    assert isinstance(paid, Decimal)
    assert isinstance(less, Decimal)
    assert base - lower == Decimal(top_up)
    assert abs(paid - less - Decimal(quota)) <= Decimal("0.01")


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_employer_position_above_the_guarantee_is_outside(agreement: str) -> None:
    """Of 300.00 set by the employer, 61.70 is the minimum and 238.30 is not.

    The 300.00 absorbs the top-up; the base is the one of the top-up alone.
    """
    post = {"incarico_professionale"}
    split = _march(
        agreement,
        post,
        IndividualElement("posizione_variabile_garantita", Decimal("61.70")),
        IndividualElement("posizione_variabile", Decimal("238.30"), tfr_relevant=False),
    )
    guaranteed = [i.item_id for i in split.pay_items if "GARANZIA" in i.item_id]
    assert not guaranteed
    assert _tfr(split) == _tfr(_march(agreement, post))
