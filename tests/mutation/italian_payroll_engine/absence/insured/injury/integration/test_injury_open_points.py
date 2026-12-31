"""What the run of a work injury leaves open: a band of the CCNL, the category."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.injury.integration.rules import (
    injury_issues,
)
from italian_payroll_engine.absence.insured.injury.models import InjuryIntegrationBand
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_ON = date(2026, 1, 9)


def _rules() -> InjuryRules:
    """Return the rules of Metalmeccanica artigianato, left open from day 151.

    Returns:
        The injury rules of the operai, with a point the text does not settle.
    """
    work = load_ccnl("metalmeccanico-artigianato").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    bands = (
        InjuryIntegrationBand(day_from=1, rate=Decimal(1)),
        InjuryIntegrationBand(day_from=151, rate=Decimal(1), open_point="a limit"),
    )
    return work.insured_absence.injury.model_copy(update={"integration_bands": bands})


def _terms(
    category: WorkerCategory | None, *, by_category: bool = True
) -> InsuredTerms:
    """Return the terms the issues read.

    Returns:
        Terms of an employer with no legacy section.
    """
    return cast(
        "InsuredTerms",
        SimpleNamespace(
            category=category, injury_by_category=by_category, rules=None, employer=None
        ),
    )


def test_the_open_point_starts_on_its_day() -> None:
    """9 June is 151 days after 9 January."""
    terms = _terms(WorkerCategory.OPERAIO)
    before = injury_issues(_rules(), terms, (_ON, date(2026, 6, 8)), _ON)
    (issue,) = injury_issues(_rules(), terms, (_ON, date(2026, 6, 9)), _ON)
    assert before == []
    assert issue.code == "injury_top_up_open"
    assert issue.message == "a limit"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == "workplace_injury"
    assert issue.cause is IssueCause.RULE


def test_no_open_point_without_rules() -> None:
    """A CCNL with no injury rules leaves nothing open here."""
    span = (_ON, date(2026, 6, 9))
    assert injury_issues(None, _terms(WorkerCategory.OPERAIO), span, _ON) == []


def test_the_category_is_asked_for_where_the_ccnl_pays_by_it() -> None:
    """Not stated, and only with rules by category."""
    span = (_ON, _ON)
    (issue,) = injury_issues(_rules(), _terms(None), span, _ON)
    assert (issue.code, issue.fact) == ("injury_category_unknown", "category")
    assert issue.message == (
        "The CCNL pays a work injury by the category of the worker; "
        "state Employment.category, the general rule is paid meanwhile."
    )
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.capability == "workplace_injury"
    assert injury_issues(_rules(), _terms(None, by_category=False), span, _ON) == []


def test_an_open_point_says_something() -> None:
    """An empty text is refused."""
    with pytest.raises(ValidationError, match="open_point"):
        InjuryIntegrationBand.model_validate({
            "day_from": 1,
            "rate": "1",
            "open_point": "",
        })
