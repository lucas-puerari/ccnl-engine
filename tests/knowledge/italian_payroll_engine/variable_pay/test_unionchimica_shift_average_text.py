"""Chimica affini PMI, art. 34: the average premium of the shifts in the other pay.

Text of 2009, PDF p. 187: who works "normalmente" in "turni avvicendati" has the
premiums of art. 17 n. 5 "computate nella retribuzione agli effetti delle festività,
delle ferie, del trattamento di malattia e infortunio, del trattamento di maternità
sulla base della maggiorazione media relativa al ciclo completo dei turni", and in the
13th "corrispondendo tanti dodicesimi per quanti sono i mesi" on shifts.

Two day shifts at 4% and a night at 34%: 42 / 3 = 14%.  Level D with three increments,
2,267.00 + 41.82 = 2,308.82, 323.23 a month.

- The 13th, a month of sickness, injury or maternity: 323.23 more.
- The end on 30 June: six twelfths of the 13th, 161.62, and in the 20 / 12 days of
  ferie matured in June, over 23.33333333: 323.23 / 23.33333333 x 1.666667 = 23.09.
- The notice of 15 of 26 days, with its twelfth (art. 2121 c.c.):
  323.23 x 13 / 12 x 15 / 26 = 202.02.
- The TFR of each is the same: art. 63 (p. 266) closes the list ("composta
  esclusivamente dai seguenti elementi") and the premiums are not in it.

The caller states the hours of the shifts of a paid day off with no turn: 34% of
2,308.82 / 175 for eight hours is 35.89, and the 6 euro of a night worked are out ("non
ha riflesso alcuno su altri istituti", art. 17 n. 9).

"Norma particolare per i turnisti" (p. 188): at 55 years, moved to day work for good,
the worker keeps "tanti centottantesimi dell'indennità di turno media percepita
nell'ultimo anno [...] quanti sono gli anni continuativamente prestati in turno
nell'azienda con un massimo di 180/180"; with 32 years of contributions 30% less.
READING: the 180ths are months, as no career reaches 180 years.  The caller works the
sum out and states it as an ``IndividualElement`` out of the TFR:

- fifteen years or more, 323.23; ten, 323.23 x 120 / 180 = 215.49;
- 32 years of contributions, fifteen on shifts: 323.23 x 70% = 226.26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent, ShiftWorkEvent
from italian_payroll_engine.inputs import IndividualElement, TerminationCause
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.working_time.event_kinds import ShiftKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import OPERAIO, run
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_unimatica_shift_premiums_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_ID = "chimica-affini-pmi-unionchimica"
_AVERAGE = Decimal("323.23")
_END = date(2026, 6, 30)
_JUNE = PayrollRun.regular(2026, 6)
_MARCH = PayrollRun.regular(2026, 3)
_run = partial(text._run, ccnl=_ID, level="D", category=OPERAIO)


def _tfr(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


def _more(
    payroll: PayrollRun, *events: WorkEvent, ended: date | None = None
) -> Decimal:
    """Return what the average adds to the pay, with the TFR base unchanged.

    Returns:
        The gross with the average less the one without it.
    """
    cause = TerminationCause.DISMISSAL
    found = _run(payroll, _AVERAGE, *events, ended=ended, cause=cause)
    without = _run(payroll, Decimal(0), *events, ended=ended, cause=cause)

    assert _tfr(found) == _tfr(without)
    return found.period_gross - without.period_gross


@pytest.mark.parametrize("away", text.AWAY, ids=["sickness", "injury", "maternity"])
def test_a_month_away_is_paid_on_the_average(away: WorkEvent) -> None:
    """The whole 323.23."""
    assert _more(_MARCH, away) == _AVERAGE


def test_the_thirteenth_holds_the_average() -> None:
    """Out of the TFR there too."""
    assert _more(PayrollRun.thirteenth(2026, 12)) == _AVERAGE


def test_the_end_of_the_employment() -> None:
    """161.62 of the 13th and 23.09 of the ferie; 202.02 more in the notice."""
    end = _more(_JUNE, ended=_END)
    notice = _more(_JUNE, NoticeIndemnityEvent(_END), ended=_END)

    assert abs(end - Decimal("184.71")) <= Decimal("0.01")
    assert notice - end == Decimal("202.02")


@pytest.mark.parametrize(("turns", "paid"), [(0, "35.89"), (1, "41.89")])
def test_the_shift_of_a_day_off_has_no_sum_of_the_night(turns: int, paid: str) -> None:
    """34% of eight hours, and 6 euro when the night is worked."""
    night = ShiftWorkEvent(
        date(2026, 3, 4), hours=Decimal(8), kind=ShiftKind.NIGHT, shifts=turns
    )
    found = _run(_MARCH, Decimal(0), night).period_gross
    plain = _run(_MARCH, Decimal(0)).period_gross

    assert found - plain == Decimal(paid)


@pytest.mark.parametrize(
    "kept",
    [
        pytest.param("323.23", id="fifteen-years"),
        pytest.param("215.49", id="ten-years"),
        pytest.param("226.26", id="contributions"),
    ],
)
def test_the_sum_kept_by_who_leaves_the_shifts(kept: str) -> None:
    """Pay of the month and of the 13th, out of the TFR."""
    element = IndividualElement(
        code="uscita_turni", monthly=Decimal(kept), tfr_relevant=False
    )
    for month, thirteenth in ((9, False), (12, True)):
        held, plain = (
            run(month, ccnl=_ID, level="D", thirteenth=thirteenth, elements=elements)
            for elements in ((element,), ())
        )

        assert held.period_gross - plain.period_gross == Decimal(kept)
        assert _tfr(held) == _tfr(plain)
