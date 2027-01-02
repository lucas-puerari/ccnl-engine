"""Cooperative sociali: the leaves, the sickness, the injury and the recall.

CCNL 2023-2025, Legacoopsociali edition (sha256
3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440), PDF pages.
C1, March 2026, one scatto: 1,563.80 a month, 60.146 a 26th, 9.4776 an hour.

- Art. 61 (p. 98): short permits, "un massimo di 38 ore nel corso dell'anno";
  the firm keeps back "una somma pari alla retribuzione" of the hours not made
  up: three hours 28.43.
- L. 300/1970 art. 24 (p. 272), the union officials, and art. 68 (p. 100), one
  day to vote away from home: a day without pay, 60.15.
- Art. 67 (p. 100): "un'aspettativa senza retribuzione e senza decorrenza
  dell'anzianità ad alcun effetto", six months; art. 45 (p. 78), nine months
  without the driving licence "senza percepire retribuzione alcuna ne maturare
  altra indennità"; L. 300/1970 art. 31 (p. 274), the term of a public office.
  The 14th "non spetta per il periodo trascorso in aspettativa non retribuita":
  art. 79 bis of the agreement signed on 26 January 2024 (CNEL T151 179967, p.
  22, sha256 581327dcc248), a paragraph the edition of 2025 leaves out.
- Art. 15 (p. 41): the permits of L. 104/1992 cut neither ferie nor 13th.
- Art. 62 bis (p. 98): the leave of art. 24 D.Lgs. 80/2015, five days at the
  last pay with the ratei of 13.5 payments: 1,563.80 x 13.5 / 12 / 30 x 5.
- Art. 64 (p. 99): the indemnity of INPS "viene anticipata" in the recall:
  1,563.80 x 13.5 / 12.  Its days count for the TFR and not for ferie and ratei,
  as the clause says of the leva (declared reading).
- Art. 69 (p. 102): 150 paid hours a year; a part time is not cut (declared).
- Art. 71 (p. 104): 100% "fino al 180° giorno".  Past it the INPS share alone:
  60.14 x 2/3 a day.  From 15 September 2025 the 180th day is 13 March.
- Art. 72 (p. 104): an injury keeps "il posto e l'anzianità a tutti gli
  effetti contrattuali".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    MilitaryRecallEvent,
    StudyPermitEvent,
    StudyPermitKind,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("cooperative-sociali")

_FIRST, _LAST = date(2026, 3, 1), date(2026, 3, 31)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_PAY = Decimal("1563.80")


def _run(*events: WorkEvent, **worker: object) -> PeriodResult:
    fields: dict[str, object] = {
        "ccnl_id": "cooperative-sociali",
        "level_code": "C1",
        "employment_period": EmploymentPeriod(date(2023, 9, 1)),
    }
    return commercio_run(*events, **(fields | worker))  # type: ignore[arg-type]


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def _ferie(result: PeriodResult) -> Decimal:
    (ferie,) = (
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FERIE
    )
    return ferie


@pytest.mark.parametrize(
    ("hours", "days", "lost"),
    [("3", None, "28.43"), ("7.6", 1, "60.15")],
    ids=["hours", "day"],
)
def test_a_short_leave_without_pay(hours: str, days: int | None, lost: str) -> None:
    """The hours or the day alone: the month of the ratei stays whole."""
    permit = AbsenceEvent(
        _WEEK[0],
        Decimal(hours),
        end_date=_WEEK[0],
        working_days=days,
        no_pay_due=True,
        suspends_accrual=False,
    )
    result = _run(permit)

    assert _items(result, "absence_deduction") == [Decimal(lost)]
    assert result.extra_months == _run().extra_months
    assert _ferie(result) == _ferie(_run())


def test_a_month_of_leave_accrues_nothing() -> None:
    """The whole of March: no pay, no ferie, no TFR, no twelfth."""
    leave = AbsenceEvent(
        _FIRST,
        Decimal("167.2"),
        end_date=_LAST,
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = _run(leave)

    assert _items(result, "absence_deduction") == [_PAY]
    assert result.period_net == Decimal(0)
    assert tfr_quota(result) == Decimal(0)
    assert _ferie(result) == Decimal(0)
    assert [m.months for m in result.extra_months] == [Decimal(2), Decimal(8)]


def test_the_permits_of_the_disabled_cut_neither_ferie_nor_ratei() -> None:
    """Three days of March, 180.44 from INPS in the place of the pay."""
    result = _run(DisabilityPermitEvent(days=_WEEK[:3]))

    assert _items(result, "absence_deduction") == [Decimal("180.44")]
    assert _items(result, "maternity_item") == [Decimal("180.44")]
    assert result.extra_months == _run().extra_months
    assert _ferie(result) == _ferie(_run())


def test_the_leave_of_the_victims_of_violence() -> None:
    """Five days at the last pay, borne by INPS: 58.6425 a day."""
    leave = GenderViolenceLeaveEvent(
        days=_WEEK, violence_base_pay=InpsSicknessBase(_PAY, Decimal(0))
    )
    result = _run(leave)

    assert _items(result, "absence_deduction") == [Decimal("300.74")]
    assert _items(result, "maternity_item") == [Decimal("293.21")]


def test_the_recall_to_arms_is_advanced_and_kept_in_the_tfr() -> None:
    """The whole of March: no ferie, no twelfth, the TFR on 1,563.80."""
    result = _run(MilitaryRecallEvent(_FIRST, _LAST))

    assert _items(result, "absence_deduction") == [_PAY]
    assert _items(result, "maternity_item") == [Decimal("1759.28")]
    assert tfr_quota(result) == Decimal("115.84")
    assert _ferie(result) == Decimal(0)
    assert [m.months for m in result.extra_months] == [Decimal(2), Decimal(8)]


@pytest.mark.parametrize(
    ("week", "pay"), [("38", "1563.80"), ("20", "823.05")], ids=["full", "part"]
)
def test_the_150_hours_of_study(week: str, pay: str) -> None:
    """The last hour is in the pay, the one after it is refused."""

    def gross(taken_before: int) -> Decimal:
        study = StudyPermitEvent(
            _WEEK[0], StudyPermitKind.RIGHT_TO_STUDY, Decimal(1), Decimal(taken_before)
        )
        return _run(
            study,
            weekly_hours=WeeklyHours(Decimal(week)),
            full_time_weekly_hours=WeeklyHours(Decimal(38)),
        ).period_gross

    assert gross(149) == Decimal(pay)
    with pytest.raises(InvalidInputError, match=r"of the 150(\.0)? the CCNL pays"):
        gross(150)


@pytest.mark.parametrize(
    ("first", "last", "inps", "firm"),
    [
        (date(2026, 3, 2), date(2026, 3, 13), "240.59", ["240.58", "180.44"]),
        (date(2025, 9, 15), date(2026, 3, 31), "1042.43", ["220.58"]),
    ],
    ids=["two-weeks", "past-day-180"],
)
def test_the_sickness_is_paid_whole_to_the_180th_day(
    first: date, last: date, inps: str, firm: list[str]
) -> None:
    """Two weeks at 661.61, the waiting days with them; then 11 days of 26."""
    result = _run(sickness_episode("s", first, last), category=WorkerCategory.OPERAIO)

    assert _items(result, "sickness_inps_item") == [Decimal(inps)]
    assert _items(result, "sickness_item") == [Decimal(i) for i in firm]


def test_an_injury_keeps_the_service() -> None:
    """The whole of March: the ferie, the twelfths and the scatti run on."""
    result = _run(WorkInjuryEvent(_FIRST, _LAST))

    assert _items(result, "seniority_earning") == [Decimal("18.59")]
    assert result.extra_months == _run().extra_months
    assert _ferie(result) == _ferie(_run())


@pytest.mark.parametrize(
    ("roles", "night_hours"),
    [(frozenset(), 0), (frozenset({"lavoratore_notturno"}), 26)],
    ids=["day-worker", "night-worker"],
)
def test_the_permits_of_a_month(roles: frozenset[str], night_hours: int) -> None:
    """A twelfth of the four days of art. 60 (p. 96) and of the 26 hours of art. 54.

    Art. 54 (p. 92): "Ai lavoratori notturni viene concessa una riduzione di
    orario di 26 ore su base annua".
    """
    result = _run(
        month=5, employment_period=EmploymentPeriod(date(2026, 5, 1)), roles=roles
    )
    accrued = {b.bucket: b.accrued for b in result.leave_balances}

    assert accrued[LeaveBucket.GIORNATE_PERMESSO] == Decimal(4) / 12
    assert accrued.get(LeaveBucket.ROL, Decimal(0)) == Decimal(night_hours) / 12
