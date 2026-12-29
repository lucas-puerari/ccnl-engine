"""Logistica art. 75, the 0.06 a day of a workplace without a canteen (p. 94).

Read on the page image, Sezione seconda: "un'indennità sostitutiva di € 0,06
giornaliere per i giorni di effettiva prestazione di lavoro", an "elemento
utile" for the notice, the TFR, the holidays, the ferie, the 13th and the
yearly payment.  Art. 73 c. 5 sets the daily quota at 1/26: 26 x 0.06 = 1.56 a
month, and a day of absence takes off 0.06.

Art. 50 c. 2 (p. 64) counts the "eventuale indennità di mensa" in the base of
Priamo, June 2026:

- staff, level 3: 1,916.84 + 30.00 = 1,946.84, 19.47 a side; with the 1.56
  1,948.40 = 19.48; with 52.00 of a company agreement 1,998.84 = 19.99;
- travelling, C3: 1,971.61 + 50.00 = 2,021.61, 20.22 a side; with the 1.56
  2,023.17 = 20.23; with the 52.00 2,073.61 = 20.74.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_STAFF = ("logistica-trasporto-confetra", "3")
_TRAVEL = ("logistica-trasporto-confetra-viaggiante", "C3")
_ROLE = frozenset({"senza_mensa"})
_CODE = "allowance_INDENNITA_MENSA_SEZIONE_SECONDA"
_PRIAMO = PensionFundEnrolment("PRIAMO", Decimal("0.01"), tfr_to_fund=True)
_DUE = [Decimal("1.56")]


def _run(
    worker: tuple[str, str],
    *events: AbsenceEvent,
    roles: frozenset[str] = _ROLE,
    legacy: bool = True,
    company: tuple[SecondLevelElement, ...] = (),
    fund: PensionFundEnrolment | None = None,
    run: PayrollRun | None = None,
    month: int = 6,
) -> PeriodResult:
    return commercio_run(
        *events,
        month=month,
        run=run,
        employer=EmployerProfile(
            headcount=Headcount(20),
            legacy_section_applicable=legacy,
            second_level_elements=company,
        ),
        ccnl_id=worker[0],
        level_code=worker[1],
        roles=roles,
        pension_fund=fund or NoPensionFund(),
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )


def _check_the_month(worker: tuple[str, str]) -> None:
    """Check the month: 1.56, none with a canteen or in the Sezione prima."""
    assert amounts(_run(worker), _CODE) == _DUE
    assert amounts(_run(worker, roles=frozenset()), _CODE) == []
    assert amounts(_run(worker, legacy=False), _CODE) == []


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_without_a_canteen() -> None:
    """Level 3: 1.56, and 1,948.40 / 26 = 74.94 off for a day, 0.06 of it."""
    _check_the_month(_STAFF)
    absence = AbsenceEvent(date(2026, 6, 10), Decimal(8), working_days=1)
    with_it, without = (
        next(
            i.amount
            for i in _run(_STAFF, absence, roles=roles).pay_items
            if i.item_id.endswith("evt0")
        )
        for roles in (_ROLE, frozenset[str]())
    )
    assert (with_it, without) == (Decimal("74.94"), Decimal("74.88"))


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_extra_months_of_the_staff() -> None:
    """The 13th and the 14th of a whole year: 1.56 each."""
    december = PayrollRun.thirteenth(2026, 12)
    assert amounts(_run(_STAFF, run=december, month=12), _CODE) == _DUE
    assert amounts(_run(_STAFF, run=PayrollRun.fourteenth(2026, 6)), _CODE) == _DUE


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_drivers_without_a_canteen() -> None:
    """Level C3: 1.56."""
    _check_the_month(_TRAVEL)


def _check_priamo(worker: tuple[str, str], paid: tuple[str, str, str]) -> None:
    """Check a side of Priamo without a canteen allowance, with each of two."""
    company = SecondLevelElement(
        "indennita_mensa",
        Decimal("52.00"),
        SecondLevelAgreement.COMPANY,
        date(2025, 1, 1),
    )
    runs = (
        _run(worker, roles=frozenset(), fund=_PRIAMO),
        _run(worker, fund=_PRIAMO),
        _run(worker, roles=frozenset(), fund=_PRIAMO, company=(company,)),
    )
    for side in ("pension_fund_employer", "pension_fund_employee"):
        assert [amounts(r, side) for r in runs] == [[Decimal(p)] for p in paid]


@pytest.mark.census("logistica-trasporto-confetra")
def test_priamo_counts_the_canteen_of_the_staff() -> None:
    """Level 3: 19.47, 19.48 and 19.99 a side."""
    _check_priamo(_STAFF, ("19.47", "19.48", "19.99"))


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_priamo_counts_the_canteen_of_the_drivers() -> None:
    """Level C3: 20.22, 20.23 and 20.74 a side."""
    _check_priamo(_TRAVEL, ("20.22", "20.23", "20.74"))
