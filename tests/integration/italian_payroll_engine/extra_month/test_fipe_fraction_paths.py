"""The fractions and the exclusions of an extra month weigh the same on every path.

FIPE art. 184 c. 4: cumulated fractions of month.

"le frazioni di mese saranno cumulate [...] un rateo mensile per ogni
trenta giorni di calendario, nonché per la eventuale frazione residua pari o
superiore a quindici giorni" (CCNL of 8 February 2018, p. 126).

- Level 4 from 1 January 2026, an absence suspending accrual after the
  first 10 (or 16) days of January and of February, March to June whole:
  20 (or 32) days make one rateo, five in all, 705.29.  A change to 20 hours
  on 1 October, outside the window, moved the June quattordicesima to
  564.23 or 846.35 (review M06).
- Hired 22 January, resigned 10 February: 10 + 10 days make one rateo of
  each extra month, 137.72 each.  The cash path stopped on a scale of zero;
  with half time from February the rateo weighs January at full time and
  February at half by their days, 103.29 (review M07).
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import CompetenceYearPlan, PayrollEngine, TaxYearPlan
from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    WeeklyHours,
)
from tests.integration.italian_payroll_engine.extra_month.test_takeover_paths import (
    paths,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled(mode="operational")
_FIPE = "pubblici-esercizi-fipe-angem"


def _fipe(**plan: object) -> CompetenceYearPlan:
    built = year(replace(commercio_l4(), ccnl_id=_FIPE), **plan)  # type: ignore[arg-type]
    funds = frozenset({"ebt", "quas", "fondo_est"})
    return replace(built, employer=replace(built.employer, contractual_funds=funds))


def _half_from(month: int) -> tuple[EmploymentChange, ...]:
    return (
        EmploymentChange(date(2026, month, 1), weekly_hours=WeeklyHours(Decimal(20))),
    )


@pytest.mark.parametrize("days", [10, 16])
@pytest.mark.parametrize("october", [False, True], ids=["no-change", "half-in-october"])
def test_two_fractions_make_one_rateo_on_every_path(days: int, october: bool) -> None:
    """Five ratei, 705.29, whatever the hours do after the window."""
    absences = {
        m: replace(
            RESIDENT_ALGHERO,
            events=(
                AbsenceEvent(
                    date(2026, m, days + 1),
                    Decimal(72),
                    hourly_rate=Decimal(10),
                    end_date=date(2026, m, monthrange(2026, m)[1]),
                    suspends_accrual=True,
                ),
            ),
        )
        for m in (1, 2)
    }
    plan = _fipe(periods=absences, changes=_half_from(10) if october else ())

    assert [r.period_gross for r in paths(plan)] == [Decimal("705.29")] * 4


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("changes", "each"),
    [((), Decimal("137.72")), (_half_from(2), Decimal("103.29"))],
    ids=["full-time", "half-from-february"],
)
def test_ten_and_ten_days_settle_one_rateo_on_both_paths(
    changes: tuple[EmploymentChange, ...], each: Decimal
) -> None:
    """22 January to 10 February: one rateo of each extra month, competence and cash."""
    plan = _fipe(changes=changes)
    plan = replace(
        plan,
        employment=replace(
            plan.employment,
            employment_period=EmploymentPeriod(
                date(2026, 1, 22),
                date(2026, 2, 10),
                ended_by=TerminationCause.RESIGNATION,
                just_cause=False,
                naspi_case=NaspiCase.ORDINARY,
            ),
        ),
    )
    competence = _ENGINE.calculate_competence_year(plan).period_results[-1]
    cash = _ENGINE.calculate_tax_year(TaxYearPlan(2026, (plan,))).period_results[-1]

    for result in (competence, cash):
        extra = [i.amount for i in result.pay_items if i.kind == "extra_month_earning"]
        assert extra == [each, each]


_MARCH_PARENTAL = replace(
    RESIDENT_ALGHERO,
    events=(
        ParentalLeaveEvent(
            date(2026, 3, 1),
            date(2026, 3, 31),
            date(2025, 6, 1),
            ParentalLeaveTaken(0, 0, 0),
        ),
    ),
)


@pytest.mark.parametrize(
    ("ccnl_id", "funds", "gross"),
    [
        ("turismo-federalberghi", {"fast", "ebnt", "quas"}, Decimal("706.54")),
        (_FIPE, {"ebt", "quas", "fondo_est"}, Decimal("705.29")),
        (
            "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
            {"ebt", "quas", "fondo_est"},
            Decimal("688.62"),
        ),
    ],
)
def test_a_parental_march_takes_its_rateo_of_the_fourteenth_on_every_path(
    ccnl_id: str, funds: set[str], gross: Decimal
) -> None:
    """Five ratei of the quattordicesima on every path (review M08).

    A parental leave before 1 December 2027 accrues no quattordicesima
    (Turismo art. 161 c. 6, FIPE art. 184 c. 6): the state keeps those days
    for the quattordicesima alone (``kind_non_accruing_days``), so the paths
    that open on a state no longer count March back in (a scale of 1.2).
    """
    built = year(replace(commercio_l4(), ccnl_id=ccnl_id), periods={3: _MARCH_PARENTAL})
    plan = replace(
        built, employer=replace(built.employer, contractual_funds=frozenset(funds))
    )

    assert [r.period_gross for r in paths(plan)] == [gross] * 4
