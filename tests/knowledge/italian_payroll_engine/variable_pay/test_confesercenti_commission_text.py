"""Confesercenti: the minimum and the average commissions of the staff paid by them.

Text of 27 February 2026 (PDF pages).  Art. 221 (p. 152): "superiore almeno del
5% [...] alla paga base nazionale conglobata", paid "mensilmente [...] tutte le
volte che tale minimo, tra stipendio e provvigione, non sia raggiunto".  Art.
224 (p. 153), tredicesima: "maturate nell'anno corrente"; art. 225 (p. 153),
quattordicesima: "percepiti nei dodici mesi precedenti la maturazione del
diritto"; art. 164 (p. 123), ferie: "una quota pari alla media delle provvigioni
percepite dagli altri colleghi del negozio o del reparto"; art. 152 (p. 117),
overtime: "della media dell'ultimo semestre solare".  Operatori di vendita,
protocol 1 art. 15 (p. 344): "la media mensile dei guadagni globali percepiti
nei dodici mesi precedenti", for every institute (nota a verbale, p. 337).

By hand, level IV: paga base 1,257.46 and contingenza 524.22 in March and June
2026, 1,292.46 and 524.22 in December.  Divisors 26 and 168.

- 800 more in a whole tredicesima (year) and quattordicesima (twelve months).
- End on 31 March: 3/12 of 600 = 150 of tredicesima, 9/12 of 800 = 600 of
  quattordicesima.  OV1 with 400: 100 and 300.
- 8 hours of permit: 800 x 8 / 168 = 38.10; 5 days of ferie of OV1: 800 x 5 /
  26 = 153.85.
- 10 hours of overtime at 15%: 800 / 168 x 10 x 1.15 = 54.76.
- 8 night hours (art. 154, 15%): 8 x 0.15 x 800 / 168 = 5.71.
- Part time 20 of 40 hours, 10 supplementary hours at 35%: an average of 400 is
  800 at full time, 800 / 168 x 10 x 1.35 = 64.29.
- 1 November 2026, with 4 November on its first Sunday: 2 x 800 / 26 = 61.54.
- Notice of more than ten years, 45 days for IV (art. 251) and 60 for OV1
  (protocol 1 art. 19), with the ratei of 14 payments: 900 x 14 / 12 x 45 / 30 =
  1,575; 900 x 14 / 12 x 2 = 2,100.
- OV1 sick from 2 to 6 March, an average of 500: 500 x 3 / 26 = 57.69 more in the
  three waiting days.
- Minimum with a fixed part of 1,000: 1,257.46 x 1.05 - 1,000 = 320.33.  With 100
  of sales it pays 220.33; with 150 of ferie too, 70.33.  Twelve days of illness,
  2 to 14 March, at an average of 400 are worth 184.615: 320.333 - 100 - 184.615 =
  35.72; at 800, 369.23, nothing.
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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.facade import BonusEvent
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    NightShiftEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("terziario-confesercenti")

_ENGINE = PayrollEngine.bundled()
_MARCH = PayrollRun.regular(year=2026, month=3)
_NOVEMBER = PayrollRun.regular(year=2026, month=11)
_JUNE = PayrollRun.fourteenth(2026, 6)
_DECEMBER = PayrollRun.thirteenth(2026, 12)
_ENDED = EmploymentPeriod(
    date(2010, 1, 1),
    date(2026, 3, 31),
    ended_by=TerminationCause.DISMISSAL,
    just_cause=False,
)
_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(5))
_PERMIT = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.ROL, Decimal(8))
_OVERTIME = OvertimeEvent(date(2026, 3, 10), Decimal(10))
_NIGHT = NightShiftEvent(date(2026, 3, 10), hours=Decimal(8))
_SUPPLEMENTARY = OvertimeEvent(
    date(2026, 3, 10), Decimal(10), kind=OvertimeKind.SUPPLEMENTARY
)
_ILLNESS = SicknessEpisode("E1", date(2026, 3, 2), date(2026, 3, 14))
_WEEK = SicknessEpisode("E2", date(2026, 3, 2), date(2026, 3, 6))
_NOTICE = NoticeIndemnityEvent(date(2026, 3, 31))
_SALES = BonusEvent(date(2026, 3, 30), Decimal(100), kind="commission")


def _run(
    run: PayrollRun,
    *events: WorkEvent,
    level: str = "IV",
    hours: int | None = None,
    period: EmploymentPeriod | None = None,
    stated: Mapping[str, str] | None = None,
) -> PeriodResult:
    amounts = {name: Decimal(v) for name, v in (stated or {}).items()}
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="terziario-confesercenti",
                level_code=level,
                category=None if level == "Q" else WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=period,
                weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                seniority=SeniorityFact.since(
                    date(2010, 1, 1), SenioritySource.EMPLOYER_RECORDS
                )
                if _NOTICE in events
                else None,
            ),
            employer=EmployerProfile(headcount=Headcount(20), patron_saint_day="06-24"),
            facts=PeriodFacts(
                events=events, commission=CommissionFacts(**amounts) if stated else None
            ),
        )
    )


def _paid(result: PeriodResult, code: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if code in i.item_id), Decimal(0))


def _missing(result: PeriodResult) -> set[str]:
    return {
        i.fact
        for i in result.issues
        if i.fact is not None and i.code.startswith("commission_") and i.blocks
    }


@pytest.mark.parametrize(
    ("run", "field", "gross"),
    [
        (_DECEMBER, "year_average", "2616.68"),
        (_JUNE, "twelve_month_average", "2581.68"),
    ],
    ids=["tredicesima", "quattordicesima"],
)
def test_an_extra_month_holds_the_average_of_its_window(
    run: PayrollRun, field: str, gross: str
) -> None:
    """800 on top of the fixed pay; the other window does not stand in."""
    other = {
        "year_average": "twelve_month_average",
        "twelve_month_average": "year_average",
    }[field]

    assert _run(run, stated={field: "800"}).period_gross == Decimal(gross)
    left_out = _run(run, stated={other: "800"})
    assert left_out.period_gross == Decimal(gross) - 800
    assert _missing(left_out) == {field}


@pytest.mark.parametrize(
    ("level", "stated", "thirteenth", "fourteenth"),
    [
        ("IV", {"twelve_month_average": "800", "year_average": "600"}, "150", "600"),
        ("OV1", {"twelve_month_average": "400"}, "100", "300"),
    ],
    ids=["level-IV", "OV1"],
)
def test_the_ratei_at_the_end_hold_the_averages(
    level: str, stated: dict[str, str], thirteenth: str, fourteenth: str
) -> None:
    """3/12 of the average of the tredicesima, 9/12 of the quattordicesima."""
    paid = _run(_MARCH, level=level, period=_ENDED, stated=stated)
    none = dict.fromkeys(stated, "0")
    zero = _run(_MARCH, level=level, period=_ENDED, stated=none)

    assert not _missing(zero)
    for code, amount in (("thirteenth", thirteenth), ("fourteenth", fourteenth)):
        item = f"extra_month_{code}"
        assert _paid(paid, item) - _paid(zero, item) == Decimal(amount)


@pytest.mark.parametrize(
    ("run", "event", "field", "amount", "more"),
    [
        (_MARCH, _FERIE, "leave_amount", "150", "150"),
        (_MARCH, _PERMIT, "twelve_month_average", "800", "38.10"),
        (_MARCH, _OVERTIME, "half_year_average", "800", "54.76"),
        (_MARCH, _NIGHT, "half_year_average", "800", "5.71"),
        (_NOVEMBER, None, "twelve_month_average", "800", "61.54"),
    ],
    ids=["ferie", "permit", "overtime", "night", "sunday-holiday"],
)
def test_an_institute_of_the_month_holds_its_window(
    run: PayrollRun, event: WorkEvent | None, field: str, amount: str, more: str
) -> None:
    """The amount by hand on top of a zero average; a blocker when unstated."""
    events = () if event is None else (event,)
    paid, zero = (_run(run, *events, stated={field: v}) for v in (amount, "0"))
    unstated = _run(run, *events, stated={"fixed_part": "1257.46"})

    assert paid.period_gross - zero.period_gross == Decimal(more)
    assert not _missing(paid)
    assert _missing(unstated) == {field}


def test_the_supplementary_hours_of_a_part_time_worker() -> None:
    """400 of commissions on 20 hours are 800 on the 40 of the divisor."""
    paid, zero = (
        _run(_MARCH, _SUPPLEMENTARY, hours=20, stated={"half_year_average": v})
        for v in ("400", "0")
    )
    assert paid.period_gross - zero.period_gross == Decimal("64.29")


@pytest.mark.parametrize(
    ("level", "field", "amount"),
    [
        ("IV", "notice_average", "1575.00"),
        ("OV1", "twelve_month_average", "2100.00"),
    ],
    ids=["IV-45-days", "OV1-60-days"],
)
def test_the_notice(level: str, field: str, amount: str) -> None:
    """The three years of art. 2121 c.c., or the twelve months of the protocol."""
    averages = {"twelve_month_average": "0"} | (
        {} if level == "OV1" else {"year_average": "0"}
    )
    paid, zero = (
        _run(_MARCH, _NOTICE, level=level, period=_ENDED, stated={**averages, field: v})
        for v in ("900", "0")
    )
    assert _paid(paid, "_evt0") - _paid(zero, "_evt0") == Decimal(amount)
    assert not _missing(paid)


def test_the_ferie_of_an_operatore_di_vendita_read_the_twelve_months() -> None:
    """Five days at 800 / 26; the amount of the colleagues is refused."""
    paid = _run(_MARCH, _FERIE, level="OV1", stated={"twelve_month_average": "800"})
    assert _paid(paid, "commission_average") == Decimal("153.85")
    assert _missing(_run(_MARCH, _FERIE, level="OV1")) == {"twelve_month_average"}


@pytest.mark.parametrize(
    ("events", "stated", "minimum"),
    [
        ((), {}, "220.33"),
        ((_FERIE,), {"leave_amount": "150"}, "70.33"),
        ((_ILLNESS,), {"twelve_month_average": "400"}, "35.72"),
        ((_ILLNESS,), {"twelve_month_average": "800"}, "0"),
    ],
    ids=["sales", "ferie", "sick-at-400", "sick-at-800"],
)
def test_the_minimum_of_105_per_cent(
    events: tuple[WorkEvent, ...], stated: dict[str, str], minimum: str
) -> None:
    """Art. 221: 100 of sales and the commissions of the absence, not twice."""
    result = _run(_MARCH, _SALES, *events, stated={"fixed_part": "1000", **stated})
    assert _paid(result, "commission_guarantee") == Decimal(minimum)
    assert not _missing(result)


def test_a_worker_without_commissions_needs_no_average() -> None:
    """No object and no commission in the month: nothing more is asked."""
    result = _run(_MARCH, _FERIE, _PERMIT, _OVERTIME)
    assert not _missing(result)
    assert not _paid(result, "commission")


def test_the_illness_of_an_operatore_di_vendita() -> None:
    """The three waiting days hold the average; unstated, it blocks."""
    paid, zero = (
        _run(_MARCH, _WEEK, level="OV1", stated={"twelve_month_average": v})
        for v in ("500", "0")
    )
    line = "_evt0_crnz"
    assert _paid(paid, line) - _paid(zero, line) == Decimal("57.69")
    assert _missing(_run(_MARCH, _WEEK, level="OV1")) == {"twelve_month_average"}
