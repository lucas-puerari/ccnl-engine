"""The ratei and the leave by the hour in the cooperatives of Logistica, art. 61.

Testo unico of 6 December 2024, signed 25 September 2025, cooperative section,
art. 61 c. 1 (p. 98): "Successivamente al 1° gennaio 2025 le ferie e gli istituti
differiti relativi a permessi, ROL, ex festività retribuite, 13ª mensilità, 14ª
mensilità, TFR, matureranno per ogni ora comunque giustificata".

June 2026 has 22 days from Monday to Friday.  A member hired on Friday 19 June
has 8 of them (19, 22 to 26, 29 and 30): 8 / 22 of a month, where arts. 18, 19
and 24 give nothing to a fraction of 12 days.  The end on 30 June pays the ratei
of 8 / 22 of a twelfth, by component:

- staff, level 3: 14th 1,916.84 * 8 / 264 = 58.09 and 30.00 * 8 / 264 = 0.91,
  59.00; the 13th with 9.70 * 8 / 264 = 0.29, 59.29;
- driver C3: 1,971.61 * 8 / 264 = 59.75 and 50.00 * 8 / 264 = 1.52, 61.27; with
  10.04 * 8 / 264 = 0.30, 61.57.

Ferie: 22 days a year, 22 twelfths of a day a month, * 8 / 22 = 8 twelfths; the
former holidays 32 * 8 / 22 = 11.64; ROL of the staff 40 * 8 / 22 = 14.55; days of
the driver 4.5 * 8 / 22 = 1.64.

Hired on 10 June the member has 15 of the 22 days: 111.16 and 110.61 for the
staff, less than the whole month of the 15-day threshold (21 days), 163.05 and
162.24.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.extra_month.builders_logistica import (
    DRIVERS,
    STAFF,
    calculate,
    employment,
    ratei,
)

_CENT = Decimal("0.01")
_COOPERATIVE = "cooperazione_soci"
_JUNE = PayrollRun.regular(2026, 6)
_LAST = date(2026, 6, 30)


def _leave(ccnl: str, hired: date, subsector: str | None) -> dict[str, Decimal]:
    result = calculate(employment(ccnl, hired), subsector, _JUNE)
    return {
        balance.bucket.value: balance.accrued_twelfths.quantize(_CENT)
        for balance in result.closing_state.accrual.leave.balances
    }


def _ratei(ccnl: str, hired: date, subsector: str | None) -> dict[str, Decimal]:
    return ratei(calculate(employment(ccnl, hired, _LAST), subsector, _JUNE))


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_month_of_the_staff() -> None:
    """Hired on 19 June: 59.29 and 59.00, 8 twelfths of ferie, ROL 14.55."""
    hired = date(2026, 6, 19)

    assert _ratei(STAFF, hired, _COOPERATIVE) == {
        "thirteenth": Decimal("59.29"),
        "fourteenth": Decimal("59.00"),
    }
    assert _leave(STAFF, hired, _COOPERATIVE) == {
        "ferie": Decimal("8.00"),
        "rol": Decimal("14.55"),
        "ex_festivita": Decimal("11.64"),
    }


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_month_of_the_driver() -> None:
    """Hired on 19 June: 61.57 and 61.27, 8 twelfths of ferie, 1.64 of the days."""
    hired = date(2026, 6, 19)

    assert _ratei(DRIVERS, hired, _COOPERATIVE) == {
        "thirteenth": Decimal("61.57"),
        "fourteenth": Decimal("61.27"),
    }
    assert _leave(DRIVERS, hired, _COOPERATIVE) == {
        "ferie": Decimal("8.00"),
        "ex_festivita": Decimal("11.64"),
        "giornate_permesso": Decimal("1.64"),
    }


@pytest.mark.parametrize("ccnl", [STAFF, DRIVERS])
def test_the_others_keep_the_threshold(ccnl: str) -> None:
    """Out of the cooperatives a fraction of 12 days matures nothing."""
    hired = date(2026, 6, 19)

    assert _ratei(ccnl, hired, None) == {}
    assert set(_leave(ccnl, hired, None).values()) == {Decimal("0.00")}


def test_a_longer_fraction_is_no_longer_a_whole_month() -> None:
    """Hired on 10 June: 15 of 22 days, where the threshold gives the month."""
    hired = date(2026, 6, 10)

    assert _ratei(STAFF, hired, _COOPERATIVE) == {
        "thirteenth": Decimal("111.16"),
        "fourteenth": Decimal("110.61"),
    }
    assert _ratei(STAFF, hired, None) == {
        "thirteenth": Decimal("163.05"),
        "fourteenth": Decimal("162.24"),
    }


@pytest.mark.parametrize(
    ("suspends", "ferie", "rol"),
    [(False, "22.00", "40.00"), (True, "11.00", "20.00")],
)
def test_only_an_hour_not_justified_matures_nothing(
    suspends: bool, ferie: str, rol: str
) -> None:
    """The absence of 1 to 15 June takes 11 of the 22 days, if it is not justified.

    Without pay but justified, it matures the ROL too, against art. 9 c. 14.
    """
    result = calculate(
        employment(STAFF),
        _COOPERATIVE,
        _JUNE,
        AbsenceEvent(
            date(2026, 6, 1),
            Decimal(88),
            end_date=date(2026, 6, 15),
            suspends_accrual=suspends,
        ),
    )
    found = {
        b.bucket.value: b.accrued_twelfths.quantize(_CENT)
        for b in result.closing_state.accrual.leave.balances
    }

    assert (found["ferie"], found["rol"]) == (Decimal(ferie), Decimal(rol))
