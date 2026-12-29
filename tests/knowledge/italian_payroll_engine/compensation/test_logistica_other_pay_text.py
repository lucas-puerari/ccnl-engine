"""Training hours, commissions and the garment kept, in Logistica.

Testo unico of 6 December 2024, signed 25 September 2025, read on the text layer:

- art. 13 c. 13 (p. 39): for training outside the normal hours "al lavoratore
  verrà riconosciuta esclusivamente la retribuzione oraria ordinaria";
- art. 13 c. 8 (p. 39): the hour of a worker paid by commission is of "la parte
  fissa, col minimo in ogni caso della retribuzione mensile di cui al presente
  CCNL";
- art. 35 c. 2 (p. 53): when the relationship ends within three months from the
  assignment the garment stays with the worker "previo rimborso del 50% del
  prezzo di acquisto".

The hour of June 2026 is a 168th of the monthly pay without the EDR of 2021:
staff, level 3, (1,916.84 + 30.00) / 168 = 11.5883; driver C3, (1,971.61 +
50.00) / 168 = 12.0334.  Four hours of training are 46.35 and 48.13; an hour of
overtime at 30% is 15.06 and 15.64, whatever the commissions of the month.  A
fixed part of 100.00 over the minimum is in the hour: (2,046.84 / 168) * 1.30 =
15.84 and (2,121.61 / 168) * 1.30 = 16.42.

A garment bought at 80.00 is kept for 40.00, off the net pay of the end.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import BonusEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

_STAFF = "logistica-trasporto-confetra"
_DRIVERS = "logistica-trasporto-confetra-viaggiante"
_DAY = date(2026, 6, 10)
_HOUR = OvertimeEvent(_DAY, Decimal(1))
_COMMISSION = BonusEvent(_DAY, Decimal(500), kind="commission")
_FIXED_PART = IndividualElement(code="superminimo", monthly=Decimal(100))


def _june(
    ccnl_id: str,
    *events: WorkEvent,
    elements: tuple[IndividualElement, ...] = (),
    hired: date = date(2025, 1, 2),
    ended: date | None = None,
    withheld: tuple[PersonalWithholding, ...] = (),
) -> PeriodResult:
    """Run June 2026 of an impiegato of level 3, or of a C3 driver.

    Returns:
        The result of the run.
    """
    staff = ccnl_id == _STAFF
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="3" if staff else "C3",
                category=WorkerCategory.IMPIEGATO if staff else WorkerCategory.OPERAIO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
                personal_withholdings=withheld,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _first(result: PeriodResult) -> Decimal:
    """Return what the first event of the run pays.

    Returns:
        The amount of its item.
    """
    (amount,) = [i.amount for i in result.pay_items if i.item_id.endswith("evt0")]
    return amount


def _tfr_base(result: PeriodResult) -> Decimal:
    """Return the base of the TFR of the run.

    Returns:
        The amount its decision states.
    """
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(tfr.inputs["base"]))


def _training(ccnl_id: str) -> Decimal:
    event = OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.TRAINING)
    result = _june(ccnl_id, event)

    assert not [i for i in result.issues if i.capability == "overtime"]
    # Art. 37 c. 2: the list of the TFR is closed and does not name the hours.
    assert _tfr_base(result) - _tfr_base(_june(ccnl_id)) == 0
    return _first(result)


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_training_hour_of_the_staff() -> None:
    """Four hours at 11.5883: 46.35."""
    assert _training(_STAFF) == Decimal("46.35")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_training_hour_of_the_driver() -> None:
    """Four hours at 12.0334: 48.13."""
    assert _training(_DRIVERS) == Decimal("48.13")


def _commission_hours(ccnl_id: str) -> tuple[Decimal, Decimal, Decimal]:
    """Return an hour of overtime alone, with commissions, with a fixed part.

    Returns:
        The three amounts.
    """
    return (
        _first(_june(ccnl_id, _HOUR)),
        _first(_june(ccnl_id, _HOUR, _COMMISSION)),
        _first(_june(ccnl_id, _HOUR, _COMMISSION, elements=(_FIXED_PART,))),
    )


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_hour_of_the_staff_paid_by_commission() -> None:
    """15.06 with or without the commissions, 15.84 with 100.00 of fixed part."""
    hour = Decimal("15.06")

    assert _commission_hours(_STAFF) == (hour, hour, Decimal("15.84"))


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_hour_of_the_driver_paid_by_commission() -> None:
    """15.64 with or without the commissions, 16.42 with 100.00 of fixed part."""
    hour = Decimal("15.64")

    assert _commission_hours(_DRIVERS) == (hour, hour, Decimal("16.42"))


def _garment(ccnl_id: str) -> Decimal:
    """Return what the end of June takes for a garment of April.

    Returns:
        The net pay without the withholding less the one with it.
    """
    last = date(2026, 6, 30)
    half = PersonalWithholding(
        "garment",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 6, 20),
        date(2026, 6, 27),
        Decimal(80) / 2,
        installment=Decimal(40),
        whole_at_end=True,
    )
    hired = date(2026, 4, 1)
    plain = _june(ccnl_id, hired=hired, ended=last)
    kept = _june(ccnl_id, hired=hired, ended=last, withheld=(half,))

    assert kept.period_gross == plain.period_gross
    return plain.period_net - kept.period_net


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_garment_kept_by_the_staff() -> None:
    """Half of 80.00, off the net."""
    assert _garment(_STAFF) == Decimal(40)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_garment_kept_by_the_driver() -> None:
    """Half of 80.00, off the net."""
    assert _garment(_DRIVERS) == Decimal(40)
