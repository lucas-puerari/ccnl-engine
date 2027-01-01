"""Notices for an unstated apprenticeship valuation."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.apprenticeship.valuation.rules import valuation_issue
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import Apprentice

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext


def _context(ccnl: CCNL, months: int) -> RunContext:
    """Build the fields used by the valuation rule.

    Returns:
        A minimal run context for the selected agreement and month.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                contract_type=Apprentice(months),
                category=WorkerCategory.OPERAIO,
                held_roles=frozenset(),
            ),
            contract=SimpleNamespace(
                ccnl=ccnl,
                level=ccnl.level_by_code("A2"),
                tctx=SimpleNamespace(competence=date(2026, 3, 1)),
            ),
        ),
    )


def test_unknown_valuation_noticed_when_it_changes_the_period() -> None:
    """A2 passes at 12 instead of 20 months when found fit."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    issue = valuation_issue(_context(ccnl, 12))

    assert issue is not None
    assert issue.code == "apprentice_valuation_unknown"
    assert issue.fact == "valuation_passed"
    assert issue.blocks is False


def test_category_selects_a_track_without_valuation() -> None:
    """A stated category disambiguates two tracks for the same level."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    track = next(t for t in ccnl.apprenticeship if "A2" in t.destination_levels)
    manual = track.model_copy(
        update={
            "name": "manual",
            "categories": (WorkerCategory.OPERAIO,),
            "valuation_months": None,
        }
    )
    clerical = track.model_copy(
        update={
            "name": "clerical",
            "categories": (WorkerCategory.IMPIEGATO,),
            "valuation_months": None,
        }
    )
    ccnl = ccnl.model_copy(update={"apprenticeship": (manual, clerical)})

    assert valuation_issue(_context(ccnl, 12)) is None


def test_unknown_valuation_in_a_month_it_leaves_alone_is_silent() -> None:
    """Month 6 of A2 is in the first period whether found fit or not."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")

    assert valuation_issue(_context(ccnl, 6)) is None
