"""Industria turistica: gender-violence leave, unpaid months and 4 October.

Text of 14 November 2016 (PDF pages) and renewal of 21 December 2024 (scan).
Level C2 in September 2026: 1,706.59, 65.6381 a day over 26.

- Renewal, p. 29, art. 130-bis: three months of leave of the law, then "a
  richiesta della lavoratrice, il periodo di congedo potrà essere prorogato di
  ulteriori 3 mesi con diritto al pagamento di un'indennità corrispondente
  all'ultima retribuzione".  Five days within the first ninety: INPS 1,706.59 x
  14 / 12 / 30 x 5 = 331.84; after them five days of pay, 328.19, taken off the
  month and paid by the employer.
- Art. 86, pp. 104-105, lists the holidays paid in a sickness and in an injury:
  4 October, a holiday by L. 151/2025, is not one, nor is it one of art. 87.
- Art. 108, p. 117: an unpaid day is a twenty-sixth, "ivi compresi i casi di
  trattenuta per assenze non retribuite": 20 of the 26 working days of
  September, 1,312.76.
- Art. 92, p. 109: study permits "per un massimo di centocinquanta ore pro capite
  in un triennio", paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    SicknessEpisode,
    StudyPermitEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.leave.study.models import StudyPermitKind
from tests.knowledge.italian_payroll_engine.federturismo_cases import CCNL, items, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_WEEK = tuple(date(2026, 9, day) for day in range(7, 12))
_BASE = InpsSicknessBase(Decimal("1706.59"), Decimal(0), paid_days=26)
_FIRMS = [
    "strutture_alberghiere",
    "imprese_viaggi_turismo",
    "parchi",
    "stabilimenti_balneari",
    "aziende_intrattenimento",
    "pubblici_esercizi",
    "aria_aperta",
]


def _leave(before: int) -> PeriodResult:
    event = GenderViolenceLeaveEvent(
        days=_WEEK, days_taken_before=Decimal(before), violence_base_pay=_BASE
    )
    return run(
        9,
        events=(event,),
        employment={"category": WorkerCategory.IMPIEGATO},
        employer={"contractual_funds": frozenset({"ebit", "fontur"})},
    )


def _of(result: PeriodResult, kind: str) -> list[str]:
    return [str(i.amount) for i in result.pay_items if i.kind == kind]


def test_the_first_ninety_days_are_of_the_inps() -> None:
    """Advanced by the employer at the last pay."""
    result = _leave(0)
    assert _of(result, "maternity_item") == ["331.84"]
    assert _of(result, "absence_integration_item") == []


def test_the_three_months_more_are_paid_as_worked() -> None:
    """What the days take off the month the employer pays."""
    result = _leave(90)
    assert _of(result, "maternity_item") == []
    assert _of(result, "absence_deduction") == ["328.19"]
    assert _of(result, "absence_integration_item") == ["328.19"]


def test_no_day_is_paid_past_the_six_months() -> None:
    """Ninety and ninety."""
    with pytest.raises(InvalidInputError, match="the 90 the CCNL adds"):
        _leave(180)


def _october(subsector: str, last: int) -> Decimal:
    """Return what a sickness from 28 September pays in October.

    Returns:
        The indemnity and the share of the employer.
    """
    sickness = SicknessEpisode(
        "s",
        date(2026, 9, 28),
        date(2026, 10, last),
        inps_recognized=True,
        inps_base=_BASE,
    )
    result = run(
        10,
        subsector,
        events=(sickness,),
        employment={"category": WorkerCategory.OPERAIO},
    )
    return sum(
        (a for k, a in items(result, "_evt0_").items() if not k.endswith("_abs")),
        Decimal(0),
    )


@pytest.mark.parametrize("subsector", _FIRMS)
def test_the_fourth_of_october_is_no_holiday_of_a_sickness(subsector: str) -> None:
    """The Sunday of 4 October adds nothing to the three days before it."""
    assert _october(subsector, 4) == _october(subsector, 3) > 0


@pytest.mark.parametrize("subsector", _FIRMS)
def test_nor_of_an_injury(subsector: str) -> None:
    """The rule of the firm leaves it out."""
    work = load_ccnl(CCNL).work_rules
    assert work is not None
    assert work.insured_absence is not None
    own = work.subsector_rules.get(subsector)
    injury = (None if own is None else own.injury_rules) or work.insured_absence.injury
    assert injury is not None
    assert injury.holiday is not None
    assert injury.holiday.excluded_days == ("10-04",)
    assert injury.holiday.includes_patron_saint


def test_every_working_day_of_an_absence_is_a_quota() -> None:
    """Twenty working days off a month of twenty-six."""
    event = AbsenceEvent(
        date(2026, 9, 1),
        Decimal(160),
        end_date=date(2026, 9, 23),
        working_days=20,
        reason="unpaid_leave",
    )
    result = run(9, events=(event,))
    assert abs(sum(items(result, "_evt0").values())) == Decimal("1312.76")


def test_the_study_permits_keep_the_month_whole() -> None:
    """The hours of the three years are paid, one more is refused."""
    day, kind = date(2026, 9, 10), StudyPermitKind.RIGHT_TO_STUDY
    taken = StudyPermitEvent(day, kind, Decimal(150))
    over = StudyPermitEvent(day, kind, Decimal(150), hours_taken_before=Decimal(1))
    assert run(9, events=(taken,)).period_gross == Decimal("1706.59")
    with pytest.raises(InvalidInputError, match="149 left of the 150"):
        run(9, events=(over,))
