"""Back pay of a health manager acquitted and taken back.

CCNL Area Sanità 2019-2021 of 23 January 2024, art. 52 c. 5 (PDF p. 88): "il
dirigente ha diritto a tutti gli assegni che sarebbero stati corrisposti nel
periodo di licenziamento, compresi gli aumenti contrattuali nel frattempo
intervenuti, [...] nonché della retribuzione di posizione in godimento all'atto
del licenziamento".

One month of 2026 of a manager in a professional post, over 20 years of service,
in EUR: 3,846.60 of tabellare + 38.47 of advance + 522.92 of fixed position
+ 177.08 of guarantee (9,100 / 13 = 700.00 in all), then
- physician: + 728.15 + 1,353.78 = 6,667.00;
- health manager: + 124.19 + 1,315.07 = 6,024.33.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ReinstatementBackpayEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    PublicEndOfService,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"

pytestmark = pytest.mark.census(
    "dirigenza-sanitaria-medico-veterinaria-aran",
    "dirigenza-sanitaria-area-sanita-aran",
)


def _restored(
    agreement: str,
    first: date,
    last: date,
    *elements: IndividualElement,
    paid: str = "0",
    roles: frozenset[str] = frozenset({"incarico_professionale"}),
) -> Decimal:
    """Settle a past span in March 2026.

    Returns:
        The gross arrears of the span.
    """
    event = ReinstatementBackpayEvent(
        date(2026, 3, 10), first, last, already_paid=Decimal(paid)
    )
    result = commercio_run(
        event,
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        employment_period=EmploymentPeriod(date(2000, 1, 1)),
        roles=roles,
        individual_elements=elements,
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "contract_renewal_arrears"),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("agreement", "due"),
    [
        pytest.param(_MEDICAL, "13334.00", id="physician"),
        pytest.param(_HEALTH, "12048.66", id="health-manager"),
    ],
)
def test_two_months_restore_the_whole_monthly_pay(agreement: str, due: str) -> None:
    """Two months are 2 x 6,667.00 or 2 x 6,024.33, less what was paid.

    Of the physician 4,000.00 was paid as alimentary allowance: 9,334.00 left.
    """
    span = date(2026, 1, 1), date(2026, 2, 28)
    assert _restored(agreement, *span) == Decimal(due)
    assert _restored(agreement, *span, paid="4000") == Decimal(due) - Decimal(4000)


@pytest.mark.parametrize(
    ("month", "due"),
    [
        pytest.param(date(2026, 1, 31), "6789.92", id="now"),
        pytest.param(date(2023, 12, 31), "6428.35", id="earlier-table"),
    ],
)
def test_the_position_pay_held_is_restored(month: date, due: str) -> None:
    """The variable position of 300.00 takes the place of the lower guarantee.

    January 2026: 6,667.00 - 177.08 + 300.00 = 6,789.92. December 2023:
    3,616.60 + 17.41 + 704.79 + 435.77 + 1,353.78 + 300.00 = 6,428.35, without
    the guarantee of 171.92 of that year.
    """
    variable = IndividualElement(
        "posizione_variabile", Decimal(300), tfr_relevant=False
    )
    assert _restored(_MEDICAL, month.replace(day=1), month, variable) == Decimal(due)


def test_replacing_a_director_is_not_restored() -> None:
    """The pay for a replacement is for work done: January stays 6,667.00."""
    roles = frozenset({"incarico_professionale", "sostituzione_sc_medica"})
    january = date(2026, 1, 1), date(2026, 1, 31)
    assert _restored(_MEDICAL, *january, roles=roles) == Decimal("6667.00")


@pytest.mark.parametrize(
    ("variable", "base"),
    [
        pytest.param(None, "13334.00", id="guarantee"),
        pytest.param("300", "12979.84", id="variable-position"),
    ],
)
def test_the_tfr_base_leaves_out_the_same_pay_as_every_month(
    variable: str | None, base: str
) -> None:
    """January restored in March: two months of the same TFR base.

    2 x 6,667.00 = 13,334.00, the 103.29 of a judicial police officer out. With
    300.00 of variable position out and no guarantee, 2 x 6,489.92 = 12,979.84.
    """
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 10),
            date(2026, 1, 1),
            date(2026, 1, 31),
            already_paid=Decimal(0),
        ),
        ccnl_id=_MEDICAL,
        level_code="DIRIGENTE",
        employment_period=EmploymentPeriod(date(2000, 1, 1)),
        roles=frozenset({"incarico_professionale", "ufficiale_polizia_giudiziaria"}),
        individual_elements=(
            ()
            if variable is None
            else (
                IndividualElement(
                    "posizione_variabile", Decimal(variable), tfr_relevant=False
                ),
            )
        ),
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    assert tfr.inputs["base"] == Decimal(base)
