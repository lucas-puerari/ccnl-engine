"""What the run of a work injury leaves open: a band of the CCNL, the category."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock, patch

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.injury.integration.rules import (
    holiday_extra,
    injury_issues,
    integration_target,
    part_integration,
    worker_rules,
)
from italian_payroll_engine.absence.insured.injury.models import InjuryIntegrationBand
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_ON = date(2026, 1, 9)
_FIRST, _LAST = date(2026, 1, 12), date(2026, 1, 13)
_PAY = MonthPay(
    MonthlyPayChain(Decimal(3000), Decimal(0), ()),
    DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    0,
    Decimal("0.2"),
)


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


@pytest.mark.parametrize("stated", [None, False])
def test_legacy_section_is_required_for_the_rate_and_holiday(
    stated: bool | None,
) -> None:
    """An unstated section leaves two distinct decisions open on Epiphany."""
    work = present(load_ccnl("logistica-trasporto-confetra").work_rules)
    rules = present(work.insured_absence)
    injury = present(rules.injury)
    holiday = SicknessHoliday(
        rate=Decimal(1),
        requires_legacy_section=True,
        provenance=present(injury.provenance),
    )
    employer = EmployerProfile(
        headcount=Headcount(20), legacy_section_applicable=stated
    )
    terms = replace(present(context().insured), rules=rules, employer=employer)
    day = date(2026, 1, 6)
    issues = injury_issues(
        injury.model_copy(update={"holiday": holiday}), terms, (day, day), day
    )
    assert [(i.code, i.fact, i.status, i.capability) for i in issues] == (
        [
            (
                "missing_fact",
                "legacy_section_applicable",
                CalculationStatus.INCOMPLETE,
                "workplace_injury",
            )
        ]
        * 2
        if stated is None
        else []
    )


@pytest.mark.parametrize("banded", [False, True])
def test_only_the_closing_rate_applies_to_the_adjustment(*, banded: bool) -> None:
    """A 50% first day and 100% final day minus EUR 20 give EUR 130."""
    bands = (
        InjuryIntegrationBand(day_from=1, rate=Decimal("0.5")),
        InjuryIntegrationBand(day_from=4, rate=Decimal(1)),
    )
    rules = _rules().model_copy(
        update={
            "integration_rate": None if banded else Decimal("0.75"),
            "integration_bands": bands if banded else (),
        }
    )
    with patch.object(
        MonthPay, "owed", autospec=True, side_effect=MonthPay.owed
    ) as owed:
        target = integration_target(
            rules, _PAY, _ON, _FIRST, _LAST, Decimal(200), adjustment=Decimal(-20)
        )
    assert target == Decimal(130 if banded else 135)
    if banded:
        assert [call.kwargs for call in owed.call_args_list] == [
            {"equivalent": True}
        ] * 2
    else:
        owed.assert_not_called()


@pytest.mark.parametrize("split_holiday", [True, False])
def test_zero_holiday_top_up_is_not_a_covered_day(*, split_holiday: bool) -> None:
    """EUR 180 target less grossed INAIL of EUR 150 gives EUR 30."""
    injury = _rules()
    holiday = SicknessHoliday(rate=Decimal(1), provenance=present(injury.provenance))
    rules = injury.model_copy(
        update={
            "integration_rate": Decimal(1),
            "integration_bands": (),
            "net_basis": True,
            "holiday": holiday if split_holiday else None,
        }
    )
    holidays = frozenset({_FIRST, date(2026, 3, 10)})
    # Whichever iterates first is out of span, so stopping there loses the next one.
    _, first = holidays
    last = first + timedelta(days=1)
    with (
        patch.object(
            MonthPay, "owed", autospec=True, side_effect=MonthPay.owed
        ) as owed,
        patch.object(
            MonthPay,
            "limit_ordinary_top_up",
            autospec=True,
            side_effect=MonthPay.limit_ordinary_top_up,
        ) as limit,
    ):
        amount, covered = part_integration(
            rules,
            _PAY,
            _ON,
            (first, last),
            Decimal(200),
            {first: Decimal(80), last: Decimal(40)},
            holidays,
            adjustment=Decimal(-20),
        )
    assert amount == Decimal(30)
    assert covered == (
        frozenset({last}) if split_holiday else frozenset({first, last})
    )
    assert limit.call_args.args[1] == first
    assert limit.call_args.kwargs == {"net_basis": True}
    if split_holiday:
        owed.assert_called_once_with(_PAY, first, first, equivalent=True)
    else:
        owed.assert_not_called()


@pytest.mark.parametrize(("average", "amount"), [(False, 25), (True, 40)])
def test_holiday_extras_compare_the_correct_ordinary_base(
    average: bool, amount: int
) -> None:
    """INAIL is EUR 48; ordinary pay reaches 75% of EUR 100 or EUR 80."""
    injury = _rules()
    holiday = SicknessHoliday(rate=Decimal(1), provenance=present(injury.provenance))
    rules = injury.model_copy(
        update={
            "integration_rate": Decimal("0.75"),
            "integration_bands": (),
            "net_basis": False,
            "average_pay": average,
        }
    )
    extra = holiday_extra(
        rules,
        load_insured_absence_rates().injury,
        _PAY,
        _ON,
        _LAST,
        _LAST,
        _FIRST,
        Decimal(80),
        frozenset({_LAST}),
        holiday,
    )
    assert extra == Decimal(amount)


def test_worker_rules_passes_seniority_as_of_the_injury() -> None:
    """Only the four completed months belong to the January 9 injury."""
    terms = replace(
        present(context().insured),
        seniority=SeniorityFact.since(
            date(2025, 8, 10), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    rules = _rules()
    clause = Mock(spec=type(rules))
    clause.for_worker.return_value = rules
    worker_rules(clause, terms, _ON)
    clause.for_worker.assert_called_once_with(
        apprentice=terms.apprentice, seniority_months=4, category=terms.category
    )


def test_an_open_point_says_something() -> None:
    """An empty text is refused."""
    with pytest.raises(ValidationError, match="open_point"):
        InjuryIntegrationBand.model_validate({
            "day_from": 1,
            "rate": "1",
            "open_point": "",
        })
