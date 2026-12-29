"""UNASCA art. 23 D cc. 5-6 (p. 25): the ratei the insurer already paid.

C. 5: "La parte di indennità afferente i ratei di 13a e 14a mensilità, e ove
trattasi di indennità INAIL anche quella afferente le ferie, sarà trattenuta
dall'azienda all'atto del loro pagamento e/o fruizione."

Level 4, hired on 1 May 2026 and sick for the whole of June.  INPS pays on
1509.81 and two twelfths of it for the 13th and 14th, over 30: 58.7148 a day.
17 days at 50% and 10 at 66.66% are 890.47, one fourteenth of it, 63.61, for
each extra month.  The top-up of June counts the part of the month alone:
1509.81 - 205.89 of the first three days - 763.26 / 0.905433 = 460.94.

- The 14th of June, two ratei of 1509.81, 251.64, less 63.61; the 13th of
  December, eight ratei of 1649.81, 1099.88 with each element to the cent, less
  63.61.
- An end on 31 July 2026: the 14th is paid, the 13th closed there less 63.61.
- An illness of December after the 13th was paid: 28 days, 929.61, a
  fourteenth 66.40 withheld by December itself for the 13th; as much is kept
  for the 14th of June 2027.
- C. 6: from day 91 the pay is half, 754.91, and the 30 days of September at
  66.66%, 1174.18, are above it: no top-up and nothing to withhold.
- An illness from 9 January to 10 April 2026: the whole pay to 8 April, half on
  9 and 10 April, a Thursday and a Friday.  April owes 411.77 of the first
  days less 313.11 of INPS, 6/7 of it over 0.905433: 115.36.  In the last two
  INPS counts 74.11 against a half pay of 68.63: no top-up, nothing to
  withhold.  8 days of ratei, 22.37 for each extra month.
- A work injury of 1 July: 27 days of INAIL at 60%.  With 8.39 a day of 13th
  and 14th in its base INAIL pays 135.92 more, 67.96 for each.  With 5.03 of
  ferie it pays 81.49 more: four days taken in August, of the 7.33 accrued by
  then (22 a year), withhold 81.49 x 4 / 7.33 = 44.45, and the end of the
  employment the 37.04 left.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.extra_month.insurer.services import RATEI_UNKNOWN
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.builders_autoscuole import autoscuole_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_BASE = InpsSicknessBase(Decimal("1509.81"), Decimal(0))
_JUNE = SicknessEpisode("S1", date(2026, 6, 1), date(2026, 6, 30), inps_base=_BASE)


def _amounts(result: PeriodResult) -> dict[str, Decimal]:
    return {
        "withheld" if i.item_id.startswith("insurer_ratei") else i.item_id: i.amount
        for i in result.pay_items
    }


def _kept(result: PeriodResult) -> dict[tuple[str, int], Decimal | None]:
    windows = result.closing_state.accrual.extra_month_windows
    return {(w.kind.value, w.payment_year): w.insurer_ratei for w in windows}


def _after_june() -> PeriodResult:
    may = autoscuole_run(PayrollRun.regular(2026, 5), PeriodState.zero())
    return autoscuole_run(PayrollRun.regular(2026, 6), may.closing_state, _JUNE)


def _fourteenth_paid() -> PeriodResult:
    return autoscuole_run(PayrollRun.fourteenth(2026, 6), _after_june().closing_state)


_PART = Decimal("63.61")


@pytest.mark.census("autoscuole-unasca")
def test_the_extra_months_pay_less_the_part_of_inps() -> None:
    """June tops up the month alone; the 14th and the 13th pay less 63.61."""
    june = _after_june()
    assert _amounts(june)["2026-06-regular_evt0_intg"] == Decimal("460.94")
    assert "withheld" not in _amounts(june)
    assert _kept(june) == {("thirteenth", 2026): _PART, ("fourteenth", 2026): _PART}

    fourteenth = _fourteenth_paid()
    assert _amounts(fourteenth)["withheld"] == _PART
    assert fourteenth.period_gross == Decimal("251.64")
    assert _kept(fourteenth) == {("thirteenth", 2026): _PART}

    thirteenth = autoscuole_run(
        PayrollRun.thirteenth(2026, 12), fourteenth.closing_state
    )
    assert _amounts(thirteenth)["withheld"] == _PART
    assert thirteenth.period_gross == Decimal("1099.88")


@pytest.mark.census("autoscuole-unasca")
def test_the_end_of_the_employment_withholds_what_is_left() -> None:
    """Before the 13th: its ratei are closed in July less 63.61, once."""
    july = autoscuole_run(
        PayrollRun.regular(2026, 7),
        _fourteenth_paid().closing_state,
        ended=date(2026, 7, 31),
    )
    assert _amounts(july)["withheld"] == _PART
    assert _kept(july) == {}


@pytest.mark.census("autoscuole-unasca")
def test_an_illness_after_the_thirteenth() -> None:
    """December withholds its own part of the 13th; that of the 14th is kept."""
    july = autoscuole_run(PayrollRun.regular(2026, 7), _fourteenth_paid().closing_state)
    paid = autoscuole_run(PayrollRun.thirteenth(2026, 12), july.closing_state)
    illness = SicknessEpisode(
        "S2", date(2026, 12, 1), date(2026, 12, 31), inps_base=_BASE
    )
    december = autoscuole_run(PayrollRun.regular(2026, 12), paid.closing_state, illness)
    assert _amounts(december)["withheld"] == Decimal("66.40")
    assert _kept(december)["fourteenth", 2027] == Decimal("66.40")


@pytest.mark.census("autoscuole-unasca")
def test_the_fourteenth_of_the_next_year() -> None:
    """The part of July 2026 is withheld in June 2027, past the tax year."""
    illness = SicknessEpisode(
        "S2", date(2026, 7, 1), date(2026, 7, 31), inps_base=_BASE
    )
    july = autoscuole_run(
        PayrollRun.regular(2026, 7),
        _fourteenth_paid().closing_state,
        illness,
        last_of_year=True,
    )
    assert _kept(july)["fourteenth", 2027] == Decimal("66.40")
    opened = PayrollEngine.close_tax_year(july.closing_state)
    january = autoscuole_run(PayrollRun.regular(2027, 1), opened)
    fourteenth = autoscuole_run(PayrollRun.fourteenth(2027, 6), january.closing_state)
    assert _amounts(fourteenth)["withheld"] == Decimal("66.40")


@pytest.mark.census("autoscuole-unasca")
def test_an_indemnity_above_the_treatment_is_the_workers() -> None:
    """C. 6: "non si farà luogo né a pagamenti né a ritenute"."""
    may = autoscuole_run(PayrollRun.regular(2026, 5), PeriodState.zero())
    long = SicknessEpisode("S1", date(2026, 6, 1), date(2026, 9, 30), inps_base=_BASE)
    september = autoscuole_run(PayrollRun.regular(2026, 9), may.closing_state, long)
    amounts = _amounts(september)
    assert amounts["2026-09-regular_evt0_inps"] == Decimal("1174.18")
    assert "2026-09-regular_evt0_intg" not in amounts
    assert _kept(september)["thirteenth", 2026] == 0


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize("last", [8, 10], ids=["whole-pay", "then-half-pay"])
def test_two_days_at_half_pay_add_no_top_up(last: int) -> None:
    """The same top-up and the same ratei with and without the two days."""
    hired = date(2026, 1, 1)
    illness = SicknessEpisode(
        "S1", date(2026, 1, 9), date(2026, 4, last), inps_base=_BASE
    )
    state = PeriodState.zero()
    for month in (1, 2, 3):
        state = autoscuole_run(
            PayrollRun.regular(2026, month), state, hired=hired
        ).closing_state
    april = autoscuole_run(PayrollRun.regular(2026, 4), state, illness, hired=hired)
    assert _amounts(april)["2026-04-regular_evt0_intg"] == Decimal("115.36")
    assert _kept(april)["thirteenth", 2026] == Decimal("22.37")


@pytest.mark.census("autoscuole-unasca")
def test_an_unknown_part_is_a_notice() -> None:
    """Hired in 2024, no state of the months before: nothing withheld, said so."""
    result = autoscuole_run(
        PayrollRun.fourteenth(2026, 6), PeriodState.zero(), hired=date(2024, 1, 1)
    )
    assert "withheld" not in _amounts(result)
    notice = next(i for i in result.issues if i.code == RATEI_UNKNOWN)
    assert not notice.blocks
    assert notice.fact == "insurer_ratei"


def _injured(extra_months_pay: str | None, ferie: str | None = None) -> PeriodResult:
    injury = WorkInjuryEvent(
        date(2026, 7, 1),
        date(2026, 7, 31),
        None if extra_months_pay is None else Decimal(extra_months_pay),
        None if ferie is None else Decimal(ferie),
    )
    return autoscuole_run(
        PayrollRun.regular(2026, 7), _fourteenth_paid().closing_state, injury
    )


@pytest.mark.census("autoscuole-unasca")
def test_the_ratei_of_inail() -> None:
    """135.92 paid in July; 67.96 each for the 13th and the 14th of 2027."""
    july = _injured("8.39")
    assert _amounts(july)["2026-07-regular_evt0_inail_ratei"] == Decimal("135.92")
    assert _amounts(july)["2026-07-regular_evt0_intg"] == Decimal("313.20")
    assert _kept(july) == {
        ("thirteenth", 2026): Decimal("131.57"),
        ("fourteenth", 2027): Decimal("67.96"),
    }


@pytest.mark.census("autoscuole-unasca")
def test_the_ratei_of_inail_not_stated() -> None:
    """A twelfth for each of the two months, half recorded for each.

    1,509.81 / 170 x 40 / 6 = 59.21 a day, x 2 / 12 = 9.868: 27 days at 60%.
    """
    july = _injured(None)
    assert _amounts(july)["2026-07-regular_evt0_inail_ratei"] == Decimal("159.86")
    assert _kept(july)["fourteenth", 2027] == Decimal("79.93")
    assert "inail_extra_months_pay" not in {i.fact for i in july.issues}


@pytest.mark.census("autoscuole-unasca")
def test_the_ferie_of_inail() -> None:
    """81.49 paid in July, withheld as the ferie are taken and at the end."""
    july = _injured("8.39", "5.03")
    assert _amounts(july)["2026-07-regular_evt0_inail_ferie"] == Decimal("81.49")
    taken = LeaveTakenEvent(date(2026, 8, 10), LeaveBucket.FERIE, Decimal(4))
    august = autoscuole_run(PayrollRun.regular(2026, 8), july.closing_state, taken)
    assert _amounts(august)["insurer_ferie_2026-08-regular"] == Decimal("44.45")
    september = autoscuole_run(
        PayrollRun.regular(2026, 9), august.closing_state, ended=date(2026, 9, 30)
    )
    assert _amounts(september)["insurer_ferie_2026-09-regular"] == Decimal("37.04")
    assert september.closing_state.accrual.leave.insurer_ferie == 0


@pytest.mark.census("autoscuole-unasca")
def test_the_ferie_of_inail_not_stated() -> None:
    """A notice that names the field, and nothing recorded."""
    july = _injured("8.39")
    assert july.closing_state.accrual.leave.insurer_ferie == 0
    notice = next(i for i in july.issues if i.fact == "inail_ferie_pay")
    assert not notice.blocks
