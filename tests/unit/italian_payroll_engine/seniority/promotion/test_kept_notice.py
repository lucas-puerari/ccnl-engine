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
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.inputs import (
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.seniority.definitions.models import PromotionRepricing
from italian_payroll_engine.seniority.promotion.services import (
    _kept_from_higher_level,
    seniority_issues,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext


def _since(day: date, promotion: SeniorityPromotion | None = None) -> SeniorityFact:
    fact = SeniorityFact.since(day, SenioritySource.EMPLOYER_RECORDS)
    return replace(fact, promotion=promotion)


_TURISMO_CONF = "turismo-confesercenti"


_PROMOTED = _since(date(2012, 3, 1), SeniorityPromotion(date(2025, 6, 1), "4"))


def _turismo_kept(
    contract_type: Permanent | Apprentice,
    chain: bool,
    fact: SeniorityFact | None = _PROMOTED,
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
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=ccnl,
            tctx=SimpleNamespace(competence=date(2026, 4, 1)),
            level=SimpleNamespace(code="5"),
        ),
        request=SimpleNamespace(
            seniority=fact,
            contract_type=contract_type,
            held_roles=frozenset(),
            employment_period=None,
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
    assert issue.capability == "seniority"
    assert issue.blocks is False


def test_an_apprentice_has_no_notice() -> None:
    """The apprentices of the CCNL are paid their own amounts, no notice."""
    assert _turismo_kept(Apprentice(months_elapsed=30), chain=True) is None


@pytest.mark.parametrize(
    "fact",
    [
        None,
        _since(date(2012, 3, 1)),
        _since(date(2012, 3, 1), SeniorityPromotion(date(2025, 6, 1), "6")),
    ],
    ids=["seniority-unknown", "never-promoted", "promoted-from-a-lower-level"],
)
def test_nothing_kept_above_the_level_of_the_run_is_no_notice(
    fact: SeniorityFact | None,
) -> None:
    """Only increments worth more than those of the level are noticed."""
    assert _turismo_kept(Permanent(), chain=True, fact=fact) is None


def test_the_run_reports_a_missing_seniority() -> None:
    """A new hire has nothing to report."""
    (issue,) = seniority_issues(run_context(seniority=None))

    assert issue.capability == "seniority"
    assert issue.fact == "seniority"
    assert seniority_issues(run_context()) == ()
