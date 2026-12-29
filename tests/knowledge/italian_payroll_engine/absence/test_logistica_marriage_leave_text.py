"""Logistica art. 20 cc. 7 and 8, the birth and the marriage (testo unico, p. 43).

Read on the page image: "un permesso di giorni 15 di calendario, con
decorrenza della retribuzione, per contrarre matrimonio", and for a birth two
days paid "al netto di quelli previsti per legge".  The month is whole.

INPS owes seven days of the marriage leave to the operai of the employers it
classifies in industry and craft (msg. 2951/2023), a day the twenty-sixth of a
month; the clause leaves the gross pay as it is, so the allowance stands for
an equal part of it:

- level 3 in June 2026, minimo and EPA, 1,946.84 x 7 / 26 = 524.15;
- a C3 driver, 2,021.61 x 7 / 26 = 544.28.

The equalisation element of art. 60 (9.70 and 10.04) is out of the pay of a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.events import DisabilityPermitEvent, InsuredPermitKind
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_WEDDING = DisabilityPermitEvent(
    tuple(date(2026, 6, day) for day in range(8, 23)),
    kind=InsuredPermitKind.MARRIAGE,
)
_ID = "logistica-trasporto-confetra"


def _june(
    *events: DisabilityPermitEvent,
    sector: TaxSector = TaxSector.INDUSTRIA,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    ccnl_id: str = _ID,
    level: str = "3",
) -> PeriodResult:
    """Return the run of June 2026 of a worker hired in January.

    Returns:
        The result of the run.
    """
    return commercio_run(
        *events,
        month=6,
        ccnl_id=ccnl_id,
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        employer=EmployerProfile(
            headcount=Headcount(20), inps_sector=sector, legacy_section_applicable=False
        ),
    )


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_marriage_leave_of_an_operaio() -> None:
    """INPS pays 524.15 of the month in industry and in craft alike."""
    for sector in (TaxSector.INDUSTRIA, TaxSector.ARTIGIANATO):
        result = _june(_WEDDING, sector=sector)
        assert paid(result, "_inps") == Decimal("524.15")
        assert paid(result, "_abs") == Decimal("524.15")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_marriage_leave_the_employer_bears() -> None:
    """The terziario and an impiegato have no allowance: the month as worked."""
    for result, plain in (
        (
            _june(_WEDDING, sector=TaxSector.TERZIARIO),
            _june(sector=TaxSector.TERZIARIO),
        ),
        (
            _june(_WEDDING, category=WorkerCategory.IMPIEGATO),
            _june(category=WorkerCategory.IMPIEGATO),
        ),
    ):
        assert paid(result, "_inps") == Decimal(0)
        assert result.period_net == plain.period_net


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_days_of_a_birth_leave_the_month_whole() -> None:
    """Two paid days: nothing to state, the month is 1,956.54."""
    assert _june().period_gross == Decimal("1956.54")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_marriage_leave_of_a_driver() -> None:
    """INPS pays 544.28 of the 2,031.65 of a C3."""
    result = _june(_WEDDING, ccnl_id=f"{_ID}-viaggiante", level="C3")
    assert paid(result, "_inps") == Decimal("544.28")
    assert paid(result, "_abs") == Decimal("544.28")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_days_of_a_birth_of_a_driver_leave_the_month_whole() -> None:
    """Two paid days: nothing to state, the month is 2,031.65."""
    driver = _june(ccnl_id=f"{_ID}-viaggiante", level="C3")
    assert driver.period_gross == Decimal("2031.65")
