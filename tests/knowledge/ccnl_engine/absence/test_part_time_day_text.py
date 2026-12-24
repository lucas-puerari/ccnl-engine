"""The day of absence of a horizontal part-timer, at 20 hours of the full week.

D.Lgs. 81/2015 art. 7 c. 2: "il suo trattamento economico e normativo è
riproporzionato in ragione della ridotta entità della prestazione lavorativa".
The worker is there on the days of the full-time week, so a day is the same
share of the month, of the pay at his hours.  Only Commercio prints it for the
part-timer: for the others it is our reading.  A run without a pattern takes the
worker as horizontal and says so in a notice.

- Commercio (text of 2019, PDF p. 94), art. 88: "la quota giornaliera di essa
  si ottiene, in tutti i casi, dividendo l'importo mensile [...] per il divisore
  convenzionale 26".
- Pubblici esercizi (text of 2018, PDF p. 116), art. 159: 1/26, "valido a tutti
  i fini contrattuali ivi compresi i casi di trattenuta per assenze non
  retribuite".
- Autoscuole (text of 2023, PDF pp. 16 and 46), art. 13 c. 3: 1/22 on a week of
  five days; art. 42 c. 14: the clauses "hanno applicazione proporzionale alla
  durata della prestazione ed alla conseguente misura della retribuzione".
- Cooperative sociali (text of 2025, PDF p. 96), art. 59: 1/26 of the month.
  An absence stated in hours stays at 1/165 for each (art. 26 F, PDF p. 55: "La
  retribuzione oraria si ottiene come stabilito dall'articolo 75").
- Turismo (text of 2010, PDF pp. 96 and 134), art. 150: 1/26, "ivi compresi i
  casi di trattenuta per assenze non retribuite"; art. 69 c. 1: "secondo i
  criteri di proporzionalità all'entità della prestazione lavorativa".
- Logistica (text of 2025, PDF pp. 71 and 86), art. 61 c. 3: 1/22; art. 56 c.
  20: the same words as Autoscuole.

April 2026, hired on 1 January 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment, PeriodResult
from ccnl_engine.errors import MissingRuleError
from ccnl_engine.events import AbsenceEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.ccnl_engine.support import regular_period

_COMMERCIO = "commercio-confcommercio"
_FIPE = "pubblici-esercizi-fipe-angem"
_CATERING = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
_AUTOSCUOLE = "autoscuole-unasca"
_COOP = "cooperative-sociali"
_TURISMO = "turismo-federalberghi"
_LOGISTICA = "logistica-trasporto-confetra"
_WEEKS = {_COOP: 38, _LOGISTICA: 39, f"{_LOGISTICA}-viaggiante": 39}
_VERTICAL = WorkPattern(
    weekday_hours=tuple(Decimal(h) for h in (8, 0, 8, 0, 4, 0, 0)),
)


def _run(
    ccnl_id: str,
    level: str,
    event: AbsenceEvent,
    *,
    hired: date = date(2026, 1, 1),
    pattern: WorkPattern | None = None,
) -> PeriodResult:
    """Return April 2026 of a worker of 20 hours with an absence.

    Returns:
        The result of the run.
    """
    return regular_period(
        ccnl_id=ccnl_id,
        level_code=level,
        month=4,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(_WEEKS.get(ccnl_id, 40))),
            work_pattern=pattern,
        ),
        events=(event,),
    )


def _day_off(day: int, last: int | None = None, days: int = 1) -> AbsenceEvent:
    end = date(2026, 4, day if last is None else last)
    return AbsenceEvent(
        date(2026, 4, day), Decimal(4 * days), end_date=end, working_days=days
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "gross", "expected"),
    [
        (_COMMERCIO, "4", "891.88", "34.30"),
        (_FIPE, "4", "826.35", "31.78"),
        (_CATERING, "4", "826.35", "31.78"),
        (_AUTOSCUOLE, "4", "789.23", "34.31"),
        (_COOP, "C1", "813.27", "31.28"),
        (_TURISMO, "4", "830.35", "31.94"),
        (_LOGISTICA, "3S", "1077.59", "46.63"),
        (f"{_LOGISTICA}-viaggiante", "C3", "1088.99", "47.12"),
    ],
)
def test_a_day_off_is_a_quota_of_the_pay_at_the_hours_worked(
    ccnl_id: str, level: str, gross: str, expected: str
) -> None:
    """891.88, 826.35, 813.27 and 830.35 over 26.

    Autoscuole: 754.92 over 22, the 789.23 less the 34.31 of the holiday on
    Saturday 25 April, paid by itself.  Logistica at 20 hours of 39: 1,010.45 and
    the 15.38 of the EPA over 22, the EDR of 2021 left out; travelling staff
    1,011.08 and 25.64.
    """
    result = _run(ccnl_id, level, _day_off(8))

    assert result.period_gross == Decimal(gross)
    assert result.unpaid_absence_deduction == Decimal(expected)
    (notice,) = [i for i in result.issues if i.fact == "work_pattern"]
    assert (notice.code, notice.blocks) == ("part_time_day_taken_as_horizontal", False)


def test_hours_off_stay_at_the_hourly_quota() -> None:
    """Cooperative sociali, 1,545.21 / 165 x 4 = 37.46."""
    event = AbsenceEvent(date(2026, 4, 8), Decimal(4))

    result = _run(_COOP, "C1", event)
    assert result.unpaid_absence_deduction == Decimal("37.46")
    assert not [i for i in result.issues if i.fact == "work_pattern"]


def test_a_day_deducted_by_the_hour_needs_no_pattern() -> None:
    """Aziende termali (PDF p. 45), art. 35: "dividendo per 173,33".

    1,681.94 / 173.33 x 4 = 38.81, whatever the days of the week.
    """
    result = _run("aziende-termali-federterme", "3", _day_off(8))
    assert result.unpaid_absence_deduction == Decimal("38.81")
    assert not [i for i in result.issues if i.fact == "work_pattern"]


def test_the_day_worked_is_paid() -> None:
    """25 of the 26 days of April off: 891.88 - 34.30 = 857.58."""
    result = _run(_COMMERCIO, "4", _day_off(1, 29, 25))

    assert result.unpaid_absence_deduction == Decimal("857.58")


def test_a_month_begun_on_the_15th_has_the_same_quota() -> None:
    """The quota is of the whole month, 891.88 / 26, not of the days employed."""
    result = _run(_COMMERCIO, "4", _day_off(22), hired=date(2026, 4, 15))

    assert result.period_gross < Decimal("891.88")
    assert result.unpaid_absence_deduction == Decimal("34.30")


def test_a_vertical_part_time_is_refused() -> None:
    """Three days a week are not the 26 of the month: the caller states the rate."""
    with pytest.raises(MissingRuleError, match="the day of a vertical part time"):
        _run(_COMMERCIO, "4", _day_off(8), pattern=_VERTICAL)
