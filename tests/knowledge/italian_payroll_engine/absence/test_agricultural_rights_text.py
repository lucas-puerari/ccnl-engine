"""Operai agricoli e florovivaisti: rights that last through an absence.

- Art. 41 (renewal of 28 May 2026, PDF p. 25): the national holidays are due "anche
  se detti lavoratori siano sospesi dal lavoro", the midweek ones "entro le prime due
  settimane dalla sospensione".
- Art. 50 (p. 29): the value of the lodging not granted counts "ai fini del calcolo
  della tredicesima e quattordicesima mensilità e del trattamento di fine rapporto".
- Allegato 15 (CCNL of 23 May 2022, PDF p. 152): the contributions to Agrifondo are
  due "anche in caso di mancata prestazione lavorativa dovuta a malattia, nell'ambito
  del periodo di comporto, infortunio, astensione obbligatoria per maternità".
"""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    AbsenceEvent,
    MaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import IndividualElement, PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    agri_run,
    posted,
)

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_FIRST, _LAST = date(2026, 9, 1), date(2026, 9, 30)


@pytest.mark.parametrize(
    "month",
    [6, 12],
    ids=["2-june", "8-december"],
)
def test_the_holiday_of_a_suspended_worker(month: int) -> None:
    """A month suspended whole, less the holiday that stays due: 55.08.

    1,432.17 / 26 x 25 = 1,377.09 off.  2 June is national; 8 December is in the
    first two weeks of a suspension from the first of the month and 25 December is
    not.  The caller tells the days absent apart: the run does not count the weeks.
    """
    days = 25
    last = calendar.monthrange(2026, month)[1]
    stop = AbsenceEvent(
        date(2026, month, 1),
        D(days) * D("6.5"),
        end_date=date(2026, month, last),
        working_days=days,
    )
    found = posted(agri_run(stop, month=month))

    assert found["base_salary"] + found["seniority"] == D("1432.17")
    assert found["evt0"] == D("1377.09")


@pytest.mark.parametrize(
    ("run", "month"),
    [
        (PayrollRun.regular(2026, 3), 3),
        (PayrollRun.fourteenth(2026, 4), 4),
        (PayrollRun.thirteenth(2026, 12), 12),
    ],
    ids=["month", "fourteenth", "thirteenth"],
)
def test_the_value_of_the_lodging(run: PayrollRun, month: int) -> None:
    """60.00 a month, whole on both extra months; 4.61 more of TFR in March."""
    lodging = IndividualElement("alloggio", D(60))
    found = posted(agri_run(run=run, month=month, individual_elements=(lodging,)))
    without = posted(agri_run(run=run, month=month))

    assert found["allowance_alloggio"] == D(60)
    assert found["tfr"] > without["tfr"]


@pytest.mark.parametrize(
    ("event", "base"),
    [
        (WorkInjuryEvent(date(2026, 9, 2), _LAST), "1432.17"),
        (
            SicknessEpisode(
                "a", date(2026, 9, 2), date(2026, 9, 20), inps_recognized=True
            ),
            "1432.17",
        ),
        (MaternityLeaveEvent(_FIRST, date(2027, 1, 31)), "1432.17"),
        (AbsenceEvent(_FIRST, D(169), end_date=_LAST, working_days=26), "0.00"),
    ],
    ids=["injury", "sickness", "maternity", "unpaid"],
)
def test_agrifondo_in_an_absence(
    event: AbsenceEvent | MaternityLeaveEvent | SicknessEpisode | WorkInjuryEvent,
    base: str,
) -> None:
    """1% each of the whole pay, 14.32, and nothing in a month without pay."""
    member = PensionFundEnrolment("AGRIFONDO", D("0.01"), tfr_to_fund=False)
    result = agri_run(event, month=9, pension_fund=member)
    (decision,) = (
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    )

    assert decision.inputs["base"] == D(base)
    assert decision.inputs["employer"] == round(D(base) / 100, 2)
    assert decision.inputs["employee"] == round(D(base) / 100, 2)
