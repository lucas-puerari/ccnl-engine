"""Confesercenti arts. 50, 53, 54 and 57 (text of 2026, pp. 50-52): apprentices.

- Art. 50: "La malattia, l'infortunio o altre cause di sospensione involontaria
  del rapporto superiore a 30 giorni consecutivi comportano la proroga del
  termine di scadenza".
- Art. 53: the further hours of art. 161 "in misura pari al 50% decorso un
  periodo pari alla metà della durata del contratto e in misura pari al 100% dal
  termine del periodo di apprendistato".
- Art. 54: for destination VI "al settimo livello per la prima metà".
- Art. 57: the apprentices "rispondono ai requisiti di iscrivibilità" at ASTER.

Destination IV, hired on 1 April 2023, in April 2026: level IV and one scatto,
1,781.68 + 20.66 = 1,802.34; after 60 days of illness still V, 1,658.01 + 20.30
= 1,678.31.  At 20 employees the further hours are 72 a year: none before month
18, then 3 a month, 6 once trained.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"
_SPRING_2023 = EmploymentPeriod(date(2023, 4, 1), None)


def _after_36(days: tuple[int, ...] | None) -> PeriodResult:
    return commercio_run(
        month=4,
        ccnl_id=_CCNL,
        level_code="IV",
        contract_type=Apprentice(36, track="standard", suspension_days=days),
        employment_period=_SPRING_2023,
    )


def _rol(result: PeriodResult) -> Decimal:
    (balance,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    )
    return Decimal(balance.accrued_twelfths) / 12


@pytest.mark.parametrize(
    ("days", "pay", "rol"),
    [((), "1802.34", 6), ((60,), "1678.31", 3), ((30,), "1802.34", 6)],
    ids=["none", "60-days", "30-days"],
)
def test_a_long_illness_moves_the_end_of_the_training(
    days: tuple[int, ...], pay: str, rol: int
) -> None:
    """The first month after the 36: the pay and the further hours."""
    result = _after_36(days)

    assert result.period_gross == Decimal(pay)
    assert _rol(result) == Decimal(rol)


@pytest.mark.parametrize(
    ("track", "months", "pay"),
    [("tabella_b_42_mesi", 41, "1136.07"), ("tabella_b_42_mesi", 42, "1257.46")],
)
def test_the_long_profile_ends_at_its_own_months(
    track: str, months: int, pay: str
) -> None:
    """The 42 months of the profiles that end at level IV."""
    result = commercio_run(
        month=4,
        ccnl_id=_CCNL,
        level_code="IV",
        contract_type=Apprentice(months, track=track, suspension_days=()),
        employment_period=EmploymentPeriod(date(2022, 10, 1), None),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]


def test_the_end_of_the_training_needs_the_suspensions() -> None:
    """An unstated illness could keep the lower level."""
    with pytest.raises(MissingRequiredFactError, match="training end"):
        _after_36(None)


@pytest.mark.parametrize(("months", "hours"), [(17, 0), (18, 3), (35, 3)])
def test_the_further_hours_of_art_53(months: int, hours: int) -> None:
    """Half of them from the middle of the training."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="IV",
        contract_type=Apprentice(months, track="standard"),
        employment_period=_SPRING_2023,
    )

    assert _rol(result) == Decimal(hours)


@pytest.mark.parametrize(("months", "level"), [(11, "VII"), (12, "VI"), (23, "VI")])
def test_the_sixth_level_from_the_middle_of_the_training(
    months: int, level: str
) -> None:
    """The seventh for twelve months of the 24."""
    period = EmploymentPeriod(date(2025, 1, 1), None)
    apprentice = commercio_run(
        ccnl_id=_CCNL,
        level_code="VI",
        contract_type=Apprentice(months, track="sesto-livello"),
        employment_period=period,
    )
    worker = commercio_run(ccnl_id=_CCNL, level_code=level, employment_period=period)

    assert amounts(apprentice, "base_salary") == amounts(worker, "base_salary")


def test_an_apprentice_is_enrolled_at_aster() -> None:
    """13.00 of the employer and 2.00 of the worker."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="IV",
        contract_type=Apprentice(3, track="standard"),
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset({"ebt", "aster"})
        ),
    )

    assert amounts(result, "aster") == [
        Decimal("13.00"),
        Decimal("1.30"),
        Decimal("2.00"),
    ]
