"""The days of an injury that accrue no tredicesima, lavoro domestico.

Art. 39 c. 3 and art. 29 c. 1-2: 10 days up to six months of seniority, 45
from six months, 180 over two years, counted over the 365 days from the event.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.extra_month.injury.rules import late_injury_days
from italian_payroll_engine.extra_month.qualification.services import non_accruing_days
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.types import present

_DOMESTIC = load_ccnl("lavoro-domestico-convivente")
_WORK = present(_DOMESTIC.work_rules)
_INSURED = present(_WORK.insured_absence)
_DAY = date(2026, 1, 1)


def _spell(start: date, days: int) -> WorkInjuryEvent:
    return WorkInjuryEvent(start, start + timedelta(days=days - 1))


def _months(months: int) -> SeniorityFact:
    return SeniorityFact(months, _DAY, SenioritySource.PAYSLIP)


@pytest.mark.parametrize(
    ("months", "days"),
    [(0, 10), (5, 10), (6, 45), (23, 45), (24, 180), (120, 180), (None, 180)],
)
def test_the_days_past_the_band_accrue_nothing(months: int | None, days: int) -> None:
    """The last day of the band still accrues, the next one does not."""
    seniority = None if months is None else _months(months)
    inside, past = _spell(_DAY, days), _spell(_DAY, days + 2)

    assert late_injury_days([inside], _DOMESTIC, seniority) == frozenset()
    late = {_DAY + timedelta(days=days), _DAY + timedelta(days=days + 1)}
    assert late_injury_days([past], _DOMESTIC, seniority) == late
    worker = SicknessWorker(seniority=seniority)
    assert non_accruing_days([past], _DOMESTIC, worker) == late


def test_the_seniority_is_that_of_the_injury_day() -> None:
    """Five months on 1 January are six on 1 February: 45 days, not 10."""
    spell = _spell(date(2026, 2, 1), 20)

    assert late_injury_days([spell], _DOMESTIC, _months(5)) == frozenset()


def test_the_injuries_of_a_year_count_together() -> None:
    """Six days and six more within 365 days of the first: two are late.

    A second injury 364 days after the first is in its year, one 365 days
    after is not.
    """
    short = _months(0)
    later = _spell(date(2026, 3, 1), 6)
    assert late_injury_days([_spell(_DAY, 6), later], _DOMESTIC, short) == {
        date(2026, 3, 5),
        date(2026, 3, 6),
    }
    long = SeniorityFact(6, date(2025, 1, 1), SenioritySource.PAYSLIP)
    first = _spell(date(2025, 1, 1), 45)
    assert late_injury_days(
        [first, _spell(date(2025, 12, 31), 1)], _DOMESTIC, long
    ) == {date(2025, 12, 31)}
    assert (
        late_injury_days([first, _spell(date(2026, 1, 1), 1)], _DOMESTIC, long)
        == frozenset()
    )


def test_one_limit_counts_each_injury_alone() -> None:
    """Commercio art. 193: 180 days of each injury, whatever the seniority."""
    commercio = load_ccnl("commercio-confcommercio")
    first, second = _spell(date(2025, 1, 1), 181), _spell(date(2025, 8, 1), 180)

    assert late_injury_days([first, second], commercio) == {date(2025, 6, 30)}


def test_a_contract_without_the_clause_accrues_throughout() -> None:
    """No contract, no work rules or no limit: no day is late."""
    spell = _spell(_DAY, 300)

    assert late_injury_days([spell], None) == frozenset()
    uninsured = _WORK.model_copy(update={"insured_absence": None})
    injury = present(_INSURED.injury).model_copy(update={"extra_month_bands": ()})
    for work in (
        None,
        uninsured,
        *(
            _WORK.model_copy(
                update={
                    "insured_absence": _INSURED.model_copy(update={"injury": clause})
                }
            )
            for clause in (None, injury)
        ),
    ):
        ccnl = _DOMESTIC.model_copy(update={"work_rules": work})
        assert late_injury_days([spell], ccnl) == frozenset()
