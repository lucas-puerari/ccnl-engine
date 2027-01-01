"""The notice of increments kept at the amounts of a higher level left.

A worker at the higher level on 1 January who goes back on the 20th: a plan that
does not know the first day of those duties keeps the amounts of the higher level.

- Commercio art. 205, 3 to 4, two increments: 2 x 21.95 = 43.90 and not 2 x 20.66 =
  41.32;
- Turismo art. 158 c. 6, 2 to 3: 72.30 and not 69.72; "a partire dal successivo
  scatto" every one is of the new level, 3 x 34.86 = 104.58 with no notice.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    EmployerProfile,
    Employment,
    Headcount,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentChange,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.seniority.definitions.models import PromotionRepricing
from italian_payroll_engine.seniority.promotion.services import (
    _kept_from_higher_level,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.mutation.italian_payroll_engine.seniority.promotion.test_pilots import (
    _ENGINE,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext

_NOTICE = "seniority_kept_from_higher_level"
_COMMERCIO, _TURISMO = "commercio-confcommercio", "turismo-federalberghi"


def _year(
    ccnl: str,
    level: str,
    seniority: SeniorityFact,
    changes: tuple[EmploymentChange, ...] = (),
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
) -> CompetenceYearResult:
    """Return the year 2026 of one worker.

    Returns:
        The result, its monthly and extra runs.
    """
    return _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                category=category,
                employment_period=EmploymentPeriod(date(2017, 6, 1)),
                seniority=seniority,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=fresh_tax_year(2026),
            employment_changes=changes,
        )
    )


def _notices(year: CompetenceYearResult) -> dict[int, CalculationIssue]:
    """Return the notice of each month, never a blocker.

    Returns:
        The issue by month; the months without the notice are left out.
    """
    found = {}
    for run in year.period_results:
        for issue in run.issues:
            if issue.code == _NOTICE:
                assert issue.blocks is False
                assert issue.fact == "seniority"
                found[run.period_id.month] = issue
    return found


def _noticed(year: CompetenceYearResult) -> dict[int, str]:
    """Return the message of the notice of each month.

    Returns:
        The message by month; the months without the notice are left out.
    """
    return {month: issue.message for month, issue in _notices(year).items()}


def _since(day: date, promotion: SeniorityPromotion | None = None) -> SeniorityFact:
    fact = SeniorityFact.since(day, SenioritySource.EMPLOYER_RECORDS)
    return replace(fact, promotion=promotion)


def _down(level: str) -> tuple[EmploymentChange, ...]:
    return (EmploymentChange(date(2026, 1, 20), level_code=level),)


def test_the_notice_names_both_amounts() -> None:
    """Two increments of level 3 paid at level 4, all the year."""
    noticed = _noticed(_year(_COMMERCIO, "3", _since(date(2019, 9, 1)), _down("4")))

    assert set(noticed) == set(range(1, 13))
    assert "left level 3 on 2026-01-20" in noticed[2]
    assert "43.90 a month full time and not 41.32" in noticed[2]


def test_no_notice_once_the_first_day_of_the_duties_is_stated() -> None:
    """The return takes the promotion of 10 December 2025 away."""
    duties = SeniorityPromotion(date(2025, 12, 10), "4")
    year = _year(_COMMERCIO, "3", _since(date(2019, 9, 1), duties), _down("4"))

    assert _noticed(year) == {}


def test_the_notice_ends_when_the_ccnl_reprices_them() -> None:
    """The third matures on 1 June: every one is of level 3 from it."""
    year = _year(_TURISMO, "2", _since(date(2017, 6, 1)), _down("3"))

    assert set(_noticed(year)) == set(range(1, 6))


def test_a_promotion_has_no_notice() -> None:
    """The amounts kept are the lower ones: 69.72 and not 72.30."""
    year = _year(_TURISMO, "3", _since(date(2019, 9, 1)), _down("2"))

    assert _noticed(year) == {}


def test_no_notice_without_increments() -> None:
    """A worker of September 2025: nothing matured, nothing kept."""
    year = _year(_COMMERCIO, "3", _since(date(2025, 9, 1)), _down("4"))

    assert _noticed(year) == {}


def test_no_notice_with_the_amount_stated() -> None:
    """The amount on the payslip is a fact, whatever the level left."""
    left = SeniorityPromotion(date(2025, 12, 10), "3")
    fact = replace(
        _since(date(2019, 9, 1), left), earned=EarnedIncrements(2, Decimal("43.90"))
    )

    assert _noticed(_year(_COMMERCIO, "4", fact)) == {}


@pytest.mark.parametrize(
    ("ccnl", "levels", "category", "months"),
    [
        ("multiservizi-anip", ("3", "2"), WorkerCategory.IMPIEGATO, 12),
        ("multiservizi-anip", ("3", "2"), WorkerCategory.OPERAIO, 0),
        ("metalmeccanico-federmeccanica", ("B1", "C3"), WorkerCategory.OPERAIO, 0),
    ],
    ids=["kept", "operai-at-once", "at-once"],
)
def test_the_notice_is_for_who_keeps_the_amounts(
    ccnl: str, levels: tuple[str, str], category: WorkerCategory, months: int
) -> None:
    """Multiservizi art. 22 keeps them for the impiegati only."""
    high, low = levels
    year = _year(ccnl, high, _since(date(2021, 9, 1)), _down(low), category=category)

    assert len(_noticed(year)) == months


def test_the_notice_cites_its_capability_and_the_rule_source() -> None:
    """The notice is about seniority and cites the CCNL rule of the increments."""
    rules = load_ccnl(_COMMERCIO).parameters.seniority_increments
    year = _year(_COMMERCIO, "3", _since(date(2019, 9, 1)), _down("4"))

    issue = _notices(year)[2]

    assert issue.capability == "seniority"
    assert rules.provenance is not None
    assert issue.source == rules.provenance.location


_ANAV = "noleggio-autobus-conducente-anav"


def test_the_months_of_a_mid_month_day_count_in_the_month_of_the_day() -> None:
    """Service from 5 Feb 2020, moved from A1 to A2 on 20 Jan 2026.

    Noleggio art. 47: more than 15 days of the month left after the biennium
    start the increment in its month, so the one of 5 Feb 2026 counts in
    February (72 months complete on 12 Feb, 71 on 1 Feb).  The two matured
    before the move keep the amount of A1, 33.10; the third matured after it
    is of A2, 32.19: 2 x 33.10 + 32.19 = 98.39, against 3 x 32.19 = 96.57.
    Without the mid-month count February shows 2 x 33.10 = 66.20 against
    2 x 32.19 = 64.38.
    """
    noticed = _noticed(_year(_ANAV, "A1", _since(date(2020, 2, 5)), _down("A2")))

    assert "98.39 a month full time and not 96.57" in noticed[2]


_TURISMO_CONF = "turismo-confesercenti"


def _turismo_kept(
    contract_type: Permanent | Apprentice, chain: bool
) -> CalculationIssue | None:
    """Return the notice of a worker of pubblici esercizi moved from level 4 to 5.

    The clause of the promotion is set on the subsector, which has none of its
    own: the cadence change of 1 January 2018 is kept, every increment matured
    before 1 June 2025 keeps the amount of level 4.

    Returns:
        The notice of the run of 1 April 2026, or ``None``.
    """
    base, _ = with_subsector(
        load_ccnl(_TURISMO_CONF), "pubblici_esercizi", None, level_code="5"
    )
    rules = base.parameters.seniority_increments
    assert rules.cadence_change is not None
    rules = rules.model_copy(
        update={
            "on_promotion": PromotionRepricing(
                at_next_increment=False,
                kept_fixed=True,
                provenance=rules.cadence_change.provenance,
            )
        }
    )
    ccnl = base.model_copy(
        update={
            "parameters": base.parameters.model_copy(
                update={"seniority_increments": rules}
            )
        }
    )
    fact = _since(date(2012, 3, 1), SeniorityPromotion(date(2025, 6, 1), "4"))
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=ccnl,
            tctx=SimpleNamespace(competence=date(2026, 4, 1)),
            level=SimpleNamespace(code="5"),
        ),
        request=SimpleNamespace(
            seniority=fact, contract_type=contract_type, held_roles=frozenset()
        ),
        chain=SimpleNamespace(seniority=chain),
        worker_category=None,
    )
    return _kept_from_higher_level(cast("RunContext", ctx))


def test_the_notice_counts_the_cadence_change_of_2018() -> None:
    """Service from 1 March 2012, 169 months on 1 April 2026.

    Increments at 36 months until 1 March 2018 (72 months), then at 48: 120 and
    168 months.  Promoted on 1 June 2025 (159 months): three matured at level
    4, 33.05 each: 99.15; then the fourth, of level 5, 32.54: 131.69.  Level 5
    alone on 4 increments: 4 x 32.54 = 130.16.
    """
    issue = _turismo_kept(Permanent(), chain=True)

    assert issue is not None
    assert "131.69 a month full time and not 130.16" in issue.message


def test_an_apprentice_has_no_notice() -> None:
    """The apprentices of the CCNL are paid their own amounts, no notice."""
    assert _turismo_kept(Apprentice(months_elapsed=30), chain=True) is None
