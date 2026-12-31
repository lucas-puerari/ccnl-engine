"""When the IVS massimale eligibility matters, and what a missing history does.

Massimale 2026: 122,295.00 EUR.  Below or at it the capped and uncapped
branches give the same contributions, so a missing history is irrelevant;
one cent beyond it, the history decides the contributions.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock, call

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.contribution.ceiling import services
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.ceiling.services import (
    IvsCeiling,
    ivs_ceiling_decision,
    resolve_ivs_ceiling,
)
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.builders import (
    make_domestic_year_rules,
    make_year_rules,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CEILING = Decimal("122295.00")
_YTD = Decimal("120000.00")
_POST_1995 = ContributionHistory(first_enrolled_on=date(2001, 9, 1))
_PRE_1996 = ContributionHistory(first_enrolled_on=date(1990, 3, 1))
_OPTED_IN = ContributionHistory(
    first_enrolled_on=date(1990, 3, 1), contributory_option=True
)


def _ivs(period: str, history: ContributionHistory | None = None) -> IvsCeiling:
    return IvsCeiling(
        ceiling=_CEILING,
        ytd_base=_YTD,
        period_base=Decimal(period),
        history=history,
        source=None,
    )


@pytest.mark.parametrize(
    ("period", "reached"),
    [
        pytest.param("2294.99", False, id="one-cent-below"),
        pytest.param("2295.00", False, id="at-the-massimale"),
        pytest.param("2295.01", True, id="one-cent-above"),
    ],
)
def test_missing_history_matters_only_beyond_the_massimale(
    period: str, *, reached: bool
) -> None:
    """120,000 + period against 122,295: only beyond it is a fact missing."""
    ivs = _ivs(period)
    assert ivs.reached is reached
    assert ivs.undetermined is reached
    assert ivs.applies is False
    if reached:
        assert ivs.reason == "required_fact_missing"
        assert ivs.status is CalculationStatus.PROVISIONAL
    else:
        assert ivs.reason == "ceiling_not_reached"
        assert ivs.status is CalculationStatus.FINAL
        assert ivs.issue() is None


def test_missing_history_beyond_the_massimale_names_the_fact() -> None:
    """The issue is incomplete and names the public field to supply."""
    rules = load_year_rules(2026, TaxSector.INDUSTRIA, 50)
    source = present(present(present(rules.inps).provenance).location)
    issue = replace(_ivs("2295.01"), source=source).issue()
    assert issue is not None
    assert issue.code == "ivs_ceiling_eligibility_unknown"
    assert issue.fact == "contribution_history"
    assert (issue.capability, issue.source) == ("inps_employee", source)
    assert issue.status is CalculationStatus.INCOMPLETE


def test_ytd_already_beyond_the_massimale_needs_the_history() -> None:
    """YTD 125,000 is past 122,295: any positive base of the run matters."""
    ivs = IvsCeiling(
        ceiling=_CEILING,
        ytd_base=Decimal("125000.00"),
        period_base=Decimal("0.01"),
        history=None,
        source=None,
    )
    assert ivs.undetermined is True


@pytest.mark.parametrize(
    ("history", "applies", "reason"),
    [
        pytest.param(_PRE_1996, False, "enrolled_before_1996", id="pre-1996"),
        pytest.param(_POST_1995, True, "first_enrolment_after_1995", id="post-1995"),
        pytest.param(_OPTED_IN, True, "contributory_option", id="opt-in"),
    ],
)
def test_known_history_decides_beyond_the_massimale(
    history: ContributionHistory, *, applies: bool, reason: str
) -> None:
    """With the history the decision is final whatever the base."""
    ivs = _ivs("2295.01", history)
    assert ivs.applies is applies
    assert ivs.reason == reason
    assert ivs.status is CalculationStatus.FINAL
    assert ivs.issue() is None


def test_rules_without_massimale_have_no_eligibility() -> None:
    """Domestic rules carry no INPS block; a sector may carry no massimale."""
    no_ceiling = make_year_rules(
        inps={
            "employee_rate": "0.0919",
            "employee_ivs_rate": "0.0919",
            "employer_rate": "0.2381",
            "employer_ivs_rate": "0.2381",
            "ceiling": None,
        }
    )
    for rules in (make_domestic_year_rules(), no_ceiling):
        assert (
            resolve_ivs_ceiling(
                rules, None, ytd_base=_YTD, period_base=Decimal("5000.00")
            )
            is None
        )


def test_rules_with_massimale_read_it_from_the_data() -> None:
    """The massimale and its source come from the INPS rules of the year."""
    rules = make_year_rules(
        inps={
            "employee_rate": "0.0919",
            "employee_ivs_rate": "0.0919",
            "employer_rate": "0.2381",
            "employer_ivs_rate": "0.2381",
            "ceiling": "122295.00",
        }
    )
    ivs = resolve_ivs_ceiling(
        rules, _POST_1995, ytd_base=_YTD, period_base=Decimal("100.00")
    )
    assert ivs is not None
    assert ivs.ceiling == _CEILING
    assert rules.inps is not None
    expected = None if rules.inps.provenance is None else rules.inps.provenance.location
    assert ivs.source == expected


def test_ivs_decision_compares_both_branches_on_the_same_facts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only €20 of the €100 base fits; the two branches keep the same run facts."""
    rules = make_year_rules().model_copy(update={"inps_ruleset": None})
    contract = FixedTerm(renewals=2)
    category = WorkerCategory.OPERAIO
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(contract_type=contract),
            contract=SimpleNamespace(year_rules=rules),
            worker_category=category,
        ),
    )
    ivs = IvsCeiling(Decimal(1000), Decimal(980), Decimal(100), None, None)
    position = object()

    def breakdown(employee: int, employer: int) -> ContributionBreakdown:
        return ContributionBreakdown(Decimal(employee), Decimal(employer), ())

    resolve = Mock(side_effect=(breakdown(2, 5), breakdown(10, 25)))
    monkeypatch.setattr(services, "resolve_contributions", resolve)
    monkeypatch.setattr(services, "additional_ivs_position", lambda _: position)
    monkeypatch.setattr(
        services,
        "contract_rules",
        lambda _: {"ivs_ceiling_eligibility": (("test:inps.ceiling", None),)},
    )

    decision = ivs_ceiling_decision(ctx, ivs)

    assert resolve.call_args_list == [
        call(
            Decimal(100),
            rules,
            contract,
            category,
            ytd_inps_base=Decimal(980),
            ivs_ceiling_applies=applies,
            additional=position,
        )
        for applies in (True, False)
    ]
    assert decision.rule_version == str(rules.year)
    assert (decision.inputs["employee_capped"], decision.inputs["employer_capped"]) == (
        Decimal(2),
        Decimal(5),
    )
    assert (
        decision.inputs["employee_uncapped"],
        decision.inputs["employer_uncapped"],
    ) == (Decimal(10), Decimal(25))
