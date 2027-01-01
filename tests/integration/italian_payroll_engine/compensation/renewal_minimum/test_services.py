"""Which runs assess the renewal regime on their minimo.

The regime of L. 199/2025 art. 1 c. 7 covers increments paid in 2026 under
renewals signed from 1 January 2024 to 31 December 2026.  A run assesses it
on the minimo when it pays one whose level has a table dated within that
window, its employer withholds tax and its tax year is 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.assurance.models import BlockerCode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    WeeklyHours,
)
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.year.builders import (
    NextYearRepository,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.period.results import PeriodResult

_RENEWAL = "rinnovo_substitute_tax"


def _june(
    ccnl: str = "metalmeccanico-federmeccanica",
    level: str = "C3",
    *,
    year: int = 2026,
    contributable_hours: ContributableHours | None = None,
    weekly_hours: WeeklyHours | None = None,
    prior_year: PriorYearTaxFacts | None = None,
    roles: frozenset[str] | None = None,
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=year, month=6),
            payment_date=date(year, 6, 27),
            ccnl_id=ccnl,
            level_code=level,
            seniority=new_hire(year),
            sector=EmploymentSector.PRIVATE,
            opening_state=PeriodState.zero(),
            contributable_hours=contributable_hours,
            weekly_hours=weekly_hours,
            prior_year=prior_year or PriorYearTaxFacts(),
            roles=roles,
        ),
        repo=NextYearRepository(),
        resolver=bundled_policies(),
    )


def _renewal_decisions(result: PeriodResult) -> list[str]:
    return [d.reason_code for d in result.decisions if d.capability == _RENEWAL]


def test_unknown_prior_income_blocks_the_run_with_its_own_fact() -> None:
    """Metalmeccanico C3, June 2026, no 2025 income: a dedicated missing fact.

    The C3 minimo rises to 2,211.43 on 1 June 2026, and its tables of 1 June
    2024 and 1 June 2025 also fall within the signing window.
    """
    result = _june()
    (decision,) = (d for d in result.decisions if d.capability == _RENEWAL)
    assert decision.reason_code == "prior_income_unknown"
    assert decision.status is CalculationStatus.PROVISIONAL
    assert decision.inputs["table_from"] == "2024-06-01"
    assert decision.inputs["minimum"] == Decimal("2211.43")
    assert (BlockerCode.MISSING_FACT, "employment_income") in {
        (b.code, b.detail) for b in result.blockers
    }
    assert not result.is_payable


def test_known_income_above_the_ceiling_rules_the_regime_out() -> None:
    """2025 income 40,000 > 33,000: a final decision and no renewal blocker."""
    result = _june(prior_year=PriorYearTaxFacts(employment_income=Decimal(40_000)))
    assert _renewal_decisions(result) == ["prior_income_above_ceiling"]
    assert _RENEWAL not in {b.feature for b in result.blockers}


def test_minimo_without_a_table_in_the_window_is_not_assessed() -> None:
    """Farmacie private: the last table of the minimo predates 2024."""
    assert _renewal_decisions(_june("farmacie-private-h121", "1")) == []


def test_household_employer_is_not_assessed() -> None:
    """A household employer withholds no tax, so applies no substitute tax."""
    result = _june(
        "lavoro-domestico-non-convivente",
        "B",
        contributable_hours=ContributableHours(Decimal(100)),
        weekly_hours=WeeklyHours(Decimal(25)),
    )
    assert _renewal_decisions(result) == []


def test_tax_year_outside_the_regime_is_not_assessed() -> None:
    """The regime covers payments of 2026 only: a June 2027 run is not assessed."""
    assert _renewal_decisions(_june(year=2027)) == []


class _RenewalFromJuly2025(BundledKnowledgeRepository):
    """Turismo with its renewal starting inside the table of June 2025."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        (renewal,) = ccnl.parameters.renewals
        moved = renewal.model_copy(update={"tables_from": date(2025, 7, 1)})
        parameters = ccnl.parameters.model_copy(update={"renewals": (moved,)})
        return ccnl.model_copy(update={"parameters": parameters})


def test_a_renewal_without_increment_posts_nothing() -> None:
    """The table before the renewal is the one paid: nothing to tax."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            seniority=new_hire(2026),
            sector=EmploymentSector.PRIVATE,
            opening_state=PeriodState.zero(),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(20_000)),
        ),
        repo=_RenewalFromJuly2025(),
        resolver=bundled_policies(),
    )

    (decision,) = [d for d in result.decisions if d.capability == _RENEWAL]
    assert decision.reason_code == "renewal_increment_in_minimum_taxed"
    assert decision.inputs["increment"] == Decimal("0.00")
    assert decision.amount == Decimal("0.00")
    assert not any(
        e.account is AccountKind.SUBSTITUTE_TAX for e in result.ledger_entries
    )


def test_the_decision_states_the_increment_outside_the_minimo() -> None:
    """C3 in June 2026: 53.17 in the minimo, 6% of it, 3.19, in the allowance.

    5% of 56.36 = 2.82.  Without the role the decision names no allowance.
    """
    prior = PriorYearTaxFacts(employment_income=Decimal(25_000))
    paid, without = (
        next(
            d
            for d in _june(prior_year=prior, roles=roles).decisions
            if d.capability == _RENEWAL
        )
        for roles in (frozenset({"maneggio_denaro"}), frozenset[str]())
    )

    assert paid.inputs["allowance_increment"] == Decimal("3.19")
    assert paid.inputs["increment"] == Decimal("56.36")
    assert paid.amount == Decimal("2.82")
    assert "allowance_increment" not in without.inputs
    assert without.inputs["increment"] == Decimal("53.17")
