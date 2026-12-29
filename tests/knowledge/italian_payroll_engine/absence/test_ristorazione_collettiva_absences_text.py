"""Ristorazione collettiva: sickness and the leaves of the parents.

CCNL of 8 February 2018 and renewal of 5 June 2024.  Level 4 in March 2026,
EUR 1,652.69; the INPS day of art. 23 D.Lgs. 151/2001 has the ratei of the two
extra months: 1,652.69 x 14 / 12 / 30 = 64.2713.

- art. 190 c. 3 (PDF p. 134): INPS pays 80%, the employer the three days of
  carenza when the sickness "superi i cinque giorni", 3 x 1,652.69 / 26 =
  190.70; art. 194: "centottanta giorni per anno", from 1 January to 31
  December;
- art. 202 (p. 141): ten hours of daily rests, 10 x 1,652.69 / 172 = 96.09, off
  the pay and advanced for INPS;
- art. 199 c. 2 c) of the renewal (p. 19): ten working days of the father at
  100% "poste a carico dell'Inps ed, anticipata dal datore di lavoro", 10 x
  64.2713 = 642.71;
- art. 199 c. 2 d) (pp. 19-20): past the nine months the parental leave has 30%
  only when "il reddito individuale dell'interessato sia inferiore a 2,5
  volte" the minimum pension: 31 x 64.2713 x 30% = 597.72, else nothing;
- art. 199 c. 8 (p. 21): the parental leave counts for the ferie, 26 / 12 a
  month, and for the 14th from 1 December 2027;
- art. 201 cc. 2-3 of 2018 (p. 141): the leave by the hour follows the law.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SicknessEpisode,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.absence.parental_cases import (
    NURSING,
    TEN_DAYS,
    decision,
)
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, run

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

_CCNL = load_ccnl(CATERING)


@pytest.mark.parametrize(
    ("last", "carenza"), [(15, ["190.70"]), (6, [])], ids=["fourteen-days", "five-days"]
)
def test_the_first_three_days_are_paid_past_five(last: int, carenza: list[str]) -> None:
    """Art. 190 c. 3 b): three days of 1/26 past the fifth day of sickness."""
    sickness = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, last))
    result = run(3, ccnl=CATERING, events=(sickness,))

    paid = [str(i.amount) for i in result.pay_items if i.item_id.endswith("_crnz")]
    assert paid == carenza


def test_the_measures_of_the_sickness_and_the_comporto() -> None:
    """Arts. 190 and 194: 80% of INPS, 180 days in the calendar year."""
    assert _CCNL.work_rules is not None
    rules = _CCNL.work_rules.sickness_rules
    assert rules is not None

    assert (
        rules.inps_regime,
        rules.full_pay_integration_rate,
        rules.carenza_min_days,
        rules.max_duration_days,
        rules.comporto_calendar_year,
    ) == ("pubblici_esercizi", Decimal("0.8"), 5, 180, True)


def test_the_daily_rests_are_paid_by_inps() -> None:
    """Art. 202: the hours off the pay come back whole, nothing of the firm."""
    assert decision(CATERING, NURSING) == (
        Decimal("96.09"),
        Decimal("96.09"),
        Decimal(0),
    )


def test_the_ten_days_of_the_father_are_paid_by_inps() -> None:
    """Art. 199 c. 2 c): 642.71 advanced for INPS, nothing of the firm."""
    _, indemnity, integration = decision(CATERING, PaternityLeaveEvent(TEN_DAYS))

    assert (indemnity, integration) == (Decimal("642.71"), Decimal(0))


@pytest.mark.parametrize(
    ("income", "indemnity"),
    [(Decimal(10000), "597.72"), (Decimal(40000), "0")],
    ids=["below", "above"],
)
def test_the_further_parental_leave_asks_the_income(
    income: Decimal, indemnity: str
) -> None:
    """Art. 199 c. 2 d): 30% past the nine months under the limit only."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2023, 6, 1),
        ParentalLeaveTaken(90, 90, 90),
        individual_income=income,
    )
    result = run(3, ccnl=CATERING, events=(leave,))

    (found,) = (d for d in result.decisions if d.capability == "parental_leave")
    assert Decimal(found.inputs["indemnity"]) == Decimal(indemnity)


def test_the_parental_leave_keeps_the_ferie() -> None:
    """Art. 199 c. 8: a whole month of leave accrues 26 / 12 days."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    result = run(4, ccnl=CATERING, events=(leave,))

    (ferie,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert ferie.accrued == Decimal(26) / 12


def test_the_fourteenth_counts_the_parental_leave_from_december_2027() -> None:
    """Art. 199 c. 8: "per la quattordicesima [...] dal 1 dicembre 2027"."""
    accrual = _CCNL.parameters.parental_leave_accrual
    assert accrual is not None

    assert accrual.accrues_from == date(2027, 12, 1)
    assert [k.value for k in accrual.kinds] == ["fourteenth"]


def test_the_leave_by_the_hour_follows_the_law() -> None:
    """Art. 201 c. 2: half the average daily hours, no number of its own."""
    assert _CCNL.work_rules is not None
    clause = _CCNL.work_rules.parental_hourly
    assert clause is not None

    assert (clause.day_hours, clause.regulated) == (None, False)
    assert clause.criterion_on(date(2026, 3, 2)) is True
