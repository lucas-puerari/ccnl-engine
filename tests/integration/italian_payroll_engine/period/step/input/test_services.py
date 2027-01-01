"""What the variable events and the amounts of a run are computed from.

Every run is March 2026.  Edilizia ANCE operai in Milano are paid the mensa
per day of presence: exempt up to 5.29 EUR a day at the site (TUIR art. 51
c. 2 lett. c), 105.80 for 20 days.  Igiene ambientale charges 10.00 a month
to its solidarity fund for a permanent worker.  ENPAIA stops the pension
contribution at 65.  Comparto Sanita pays 150 hours of study, prorated on a
fixed term (art. 62 c. 2).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    FringeEvent,
    NightShiftEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.family.inputs import Dependent, DependentRelationship
from italian_payroll_engine.inputs import (
    EmployerActivity,
    EmploymentSector,
    FamilyComposition,
    FixedTerm,
    PriorYearTaxFacts,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.sanita_cases import run as sanita_run

_REPO = bundled_repository()


def _request(ccnl_id: str, level: str, **facts: object) -> PeriodCalculationRequest:
    facts.setdefault("employer", EmployerProfile(headcount=Headcount(50)))
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        opening_state=PeriodState.zero(),
        **facts,  # type: ignore[arg-type]
    )


def _child(income: Decimal | None) -> Dependent:
    return Dependent(
        DependentRelationship.CHILD,
        birth_date=date(2015, 1, 1),
        own_income=income,
        dependent_from=None,
        dependent_until=None,
    )


@pytest.mark.parametrize(
    ("family", "fact"),
    [(None, None), (FamilyComposition(dependents=(_child(None),)), "own_income")],
    ids=["no-composition", "child-of-unknown-income"],
)
def test_a_fringe_over_the_threshold_asks_for_the_income_of_a_known_child(
    family: FamilyComposition | None, fact: str | None
) -> None:
    """Without a composition no child's income is what is missing."""
    result = calculate_period(
        _request(
            "commercio-confcommercio",
            "4",
            family_composition=family,
            events=(FringeEvent(date(2026, 3, 10), Decimal(1500)),),
        ),
        repo=_REPO,
        resolver=bundled_policies(),
    )
    (issue,) = (i for i in result.issues if i.code == "fringe_threshold_undetermined")
    assert issue.fact == fact


@pytest.mark.parametrize(
    ("used", "on_the_night_work"),
    [(Decimal(0), Decimal("15.00")), (Decimal(1500), Decimal(0))],
    ids=["cap-free", "cap-used-up"],
)
def test_night_work_takes_the_substitute_tax_while_the_cap_lasts(
    used: Decimal, on_the_night_work: Decimal
) -> None:
    """L. 199/2025 art. 1 cc. 10-11: 15% on 100 EUR, up to 1,500 a year."""
    zero = PeriodState.zero()
    opening = replace(
        zero, cash=replace(zero.cash, work_time_regime=RegimeCapAccount(used))
    )

    def substitute_tax(*events: NightShiftEvent) -> Decimal:
        request = _request(
            "commercio-confcommercio",
            "4",
            sector=EmploymentSector.PRIVATE,
            employer=EmployerProfile(
                headcount=Headcount(50), activity=EmployerActivity.OTHER
            ),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(20_000)),
            events=events,
        )
        result = calculate_period(
            replace(request, opening_state=opening),
            repo=_REPO,
            resolver=bundled_policies(),
        )
        return sum(
            (
                e.amount
                for e in result.ledger_entries
                if e.account is AccountKind.SUBSTITUTE_TAX
            ),
            Decimal(0),
        )

    night = NightShiftEvent(date(2026, 3, 10), Decimal(100))
    assert substitute_tax(night) - substitute_tax() == on_the_night_work


def _study(hours: int) -> StudyPermitEvent:
    return StudyPermitEvent(
        date(2026, 3, 2),
        StudyPermitKind.RIGHT_TO_STUDY,
        Decimal(hours),
        Decimal(82),
    )


def test_a_fixed_term_study_bank_follows_its_own_term() -> None:
    """150 x 212 / 365 = 87.12 hours from January to July: 5 after 82 fit."""
    term = FixedTerm(term_ends_on=date(2026, 7, 31))
    sanita_run(3, _study(5), hired=date(2026, 1, 1), fixed_term=term)
    with pytest.raises(InvalidInputError, match="hours of right_to_study"):
        sanita_run(3, _study(6), hired=date(2026, 1, 1), fixed_term=term)


def test_a_permanent_study_bank_is_whole() -> None:
    """The 150 hours are not prorated: 6 after 82 fit."""
    result = sanita_run(3, _study(6), hired=date(2026, 1, 1))
    assert any(d.rule.endswith("right_to_study") for d in result.decisions)
