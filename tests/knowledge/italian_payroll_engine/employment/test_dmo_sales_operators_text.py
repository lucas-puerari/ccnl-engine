"""DMO, operatori di vendita: Allegato 3 of the Testo Unico of 29 September 2025.

- Art. 12 (PDF p. 73): sickness and injury, "a) Fino a 6 anni 8 5 3 b) Oltre 6 anni
  12 8 4", months of the post kept, of full and of half pay, for the worker "non in
  prova"; the injury holds the INAIL indemnity.
- Art. 20 (p. 75): notice of 30, 45 and 60 days, up to 5, 10 and over 10 years.
- Art. 6 (p. 72): four days for the abolished holidays and "9 giornate all'anno", a
  twelfth a month.
- Art. 23 (p. 76) and art. 7 (p. 73): fines of "mezza giornata di retribuzione", of
  "10% (dieci per cento)" of a day for an unjustified absence; art. 15 (p. 75): "per
  retribuzione si intende la media mensile dei guadagni globali percepiti nei dodici
  mesi precedenti".
- Art. 18 (p. 75): the extra months stay whole in the absences for sickness and
  injury within the terms of the job kept.

By hand, OV1, 1,717.04 a month, a day of pay 1,717.04 / 26 = 66.04:

- ill from Monday 2 to Wednesday 11 March 2026, nine working days, 594.36 taken and
  given back: three of waiting 198.12, six at 50% of INPS 198.12 and 198.12 of the
  employer;
- injured on 9 January: two days of waiting in full, 132.08; March, the pay less the
  INAIL 60% of 31 days: 1,717.04 / 168 x 40 / 6 x 14 / 12 for the 13th and 14th x
  60% x 31 = 1,478.56; 1,717.04 - 1,478.56 = 238.48;
- the notice with the ratei: 1,732.54 (one scatto of 15.50) x 14 / 12 = 2,021.30;
  1,748.04 x 1.5 x 14 / 12 = 3,059.07; 1,779.04 x 2 x 14 / 12 = 4,151.09;
- 72 hours a year, 6 a month, from the hire; 32, 2.67 a month;
- the fine 33.02 or 6.60, below the four hours of the law, 40.88; with 1,000.00 of
  average commissions the day is 2,717.04 / 26 = 104.50: half, 52.25, is above the
  40.88 of the law, a tenth is 10.45.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    DisciplinaryFineEvent,
    NoticeIndemnityEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_END = date(2026, 3, 31)
_INJURY = WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31))


def _run(
    *events: WorkEvent,
    month: int = 3,
    period: EmploymentPeriod | None = None,
    commission: str = "0",
) -> PeriodResult:
    return commercio_run(
        *events,
        month=month,
        facts=PeriodFacts(
            commission=CommissionFacts(twelve_month_average=Decimal(commission))
        ),
        ccnl_id="dmo-federdistribuzione",
        level_code="OV1",
        employment_period=period or EmploymentPeriod(date(2025, 1, 1), None),
    )


def _line(result: PeriodResult, suffix: str) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith(f"_evt0{suffix}")),
        Decimal(0),
    )


def test_an_illness_is_paid_in_full_from_the_first_day() -> None:
    """The waiting days and the days of INPS reach the whole pay."""
    result = _run(SicknessEpisode("a", date(2026, 3, 2), date(2026, 3, 11)))

    lines = {s: _line(result, s) for s in ("_abs", "_crnz", "_inps", "_intg")}
    assert lines == {
        "_abs": Decimal("594.36"),
        "_crnz": Decimal("198.12"),
        "_inps": Decimal("198.12"),
        "_intg": Decimal("198.12"),
    }


@pytest.mark.parametrize("level", ["OV1", "OV2"])
def test_the_months_of_the_table(level: str) -> None:
    """5 and 3 months within 12, 8 and 4 within 18; the same for the injury."""
    work = load_ccnl("dmo-federdistribuzione").work_rules
    assert work is not None
    sickness = work.sickness_rules_by_level[level]
    assert sickness.after_probation
    assert sickness.cumulation is not None
    assert [
        (b.seniority_months_from, b.full_pay_months, b.comporto_months, b.window_months)
        for b in sickness.cumulation.bands
    ] == [(0, 5, 8, 12), (72, 8, 12, 18)]
    for months, full, end in ((71, 5, 8), (72, 8, 12)):
        rules = work.injury_rules_by_level[level].for_worker(
            apprentice=False, seniority_months=months
        )
        assert [(b.month_from, b.rate) for b in rules.integration_bands[1:]] == [
            (full, Decimal("0.5")),
            (end, Decimal(0)),
        ]


@pytest.mark.parametrize(
    ("month", "suffix", "amount"),
    [(1, "_crnz", "132.08"), (3, "_intg", "238.48"), (7, "_intg", "0")],
    ids=["waiting-days", "full-pay", "half-pay-below-inail"],
)
def test_an_injury_reaches_the_pay_of_the_table(
    month: int, suffix: str, amount: str
) -> None:
    """The employer tops the INAIL indemnity up for the five full months."""
    assert _line(_run(_INJURY, month=month), suffix) == Decimal(amount)


@pytest.mark.parametrize(
    ("hired", "amount"),
    [(2023, "2021.30"), (2020, "3059.07"), (2014, "4151.09")],
    ids=["30-days", "45-days", "60-days"],
)
def test_the_notice_not_given(hired: int, amount: str) -> None:
    """Dismissed on 31 March 2026 without notice."""
    period = EmploymentPeriod(
        date(hired, 1, 1), _END, ended_by=TerminationCause.DISMISSAL, just_cause=False
    )

    assert _line(_run(NoticeIndemnityEvent(_END), period=period), "") == Decimal(amount)


def test_a_new_hire_accrues_the_thirteen_days() -> None:
    """No ramp: 6 hours and 2 hours 40 minutes in the first months."""
    result = _run(period=EmploymentPeriod(date(2026, 1, 1), None))
    accrued = {
        b.bucket: Decimal(b.accrued_twelfths) / 12
        for b in result.closing_state.accrual.leave.balances
    }

    assert accrued[LeaveBucket.ROL] == Decimal(6)
    assert accrued[LeaveBucket.EX_FESTIVITA] == Decimal(32) / 12


@pytest.mark.parametrize(
    ("absence", "commission", "withheld"),
    [
        (False, "0", "33.02"),
        (True, "0", "6.60"),
        (False, "1000", "40.88"),
        (True, "1000", "10.45"),
    ],
    ids=["other", "absence", "other-commissions", "absence-commissions"],
)
def test_a_fine_stops_at_the_cap_of_the_protocol(
    *, absence: bool, commission: str, withheld: str
) -> None:
    """50.00 asked."""
    fine = DisciplinaryFineEvent(date(2026, 3, 16), Decimal(50), absence)
    result = _run(fine, commission=commission)

    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]


@pytest.mark.parametrize("run_kind", ["thirteenth", "fourteenth"])
def test_an_illness_leaves_the_extra_months_whole(run_kind: str) -> None:
    """Art. 18: ill for the whole of March, within the eight months."""

    def paid(events: dict[int, tuple[SicknessEpisode, ...]]) -> Decimal:
        year = calculate_competence_year(
            year_plan(
                2026,
                "dmo-federdistribuzione",
                "OV1",
                events=events,
                employment_period=EmploymentPeriod(date(2025, 1, 1), None),
                seniority=SeniorityFact.since(
                    date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        (gross,) = (
            r.period_gross
            for r in year.period_results
            if r.run is not None and r.run.run_kind.value == run_kind
        )
        return gross

    ill = SicknessEpisode("a", date(2026, 3, 1), date(2026, 3, 31))

    assert paid({3: (ill,)}) == paid({}) > Decimal(1700)
