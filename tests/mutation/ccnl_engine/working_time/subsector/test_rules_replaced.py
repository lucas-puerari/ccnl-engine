"""What a sub-sector sets in place of the CCNL's, clause by clause."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.absence.insured.injury_models import InjuryRules
from ccnl_engine.agreement.coverage.models import CCNLWorkRules
from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.apprenticeship.models import ApprenticeshipUnderClassification
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.accrual_comparison.models import AccrualComparison
from ccnl_engine.compensation.accrual_rule.models import ExtraMonthAccrualRule
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.leave.types import MonthCredit
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus, RuleProvenance
from ccnl_engine.variable_pay.commission.models import (
    CommissionGuarantee,
    CommissionPay,
)
from ccnl_engine.variable_pay.crew.models import CrewCover
from ccnl_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    TimeSupplements,
    WorkKind,
)
from ccnl_engine.working_time.standby.models import StandbyRules
from ccnl_engine.working_time.subsector.models import SubsectorRules
from ccnl_engine.working_time.subsector.rules import subsectors_of, with_subsector

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL

_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_LOGISTICA = load_ccnl("logistica-trasporto-confetra")
_OPERAIO = WorkerCategory.OPERAIO


def _series(value: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
            ),
        )
    )


def _in(work: CCNLWorkRules | None, subsector: str | None) -> CCNL:
    ccnl, _ = with_subsector(
        _LOGISTICA.model_copy(update={"work_rules": work}), subsector, _OPERAIO
    )
    return ccnl


@pytest.mark.parametrize("work", [None, CCNLWorkRules()])
def test_a_ccnl_without_rules_of_time_is_unchanged(work: CCNLWorkRules | None) -> None:
    """No work rules, or none of time: nothing to choose and no fact to ask."""
    ccnl = _LOGISTICA.model_copy(update={"work_rules": work})

    assert with_subsector(ccnl, None, _OPERAIO) == (ccnl, False)


@pytest.mark.parametrize("codes", [{"ebna"}, {"sanilog"}])
def test_a_fund_alone_names_its_subsector(codes: set[str]) -> None:
    """EBNA is for the artigianato, Sanilog for all but it: each one names it."""
    parameters = _LOGISTICA.parameters
    funds = [f for f in parameters.health_funds if f.code in codes]
    ccnl = _LOGISTICA.model_copy(
        update={
            "work_rules": None,
            "parameters": parameters.model_copy(update={"health_funds": funds}),
        }
    )

    assert subsectors_of(ccnl) == {"artigianato"}


def test_an_una_tantum_names_its_sub_sectors() -> None:
    """Those it is for and those it leaves out are codes of the CCNL."""
    una = load_ccnl("agenti-immobiliari-fiaip").parameters.una_tantum[0]
    parameters = _LOGISTICA.parameters.model_copy(
        update={
            "health_funds": (),
            "una_tantum": (
                una.model_copy(update={"subsectors": ("travel",)}),
                una.model_copy(update={"excluded_subsectors": ("parks",)}),
            ),
        }
    )
    ccnl = _LOGISTICA.model_copy(update={"work_rules": None, "parameters": parameters})

    assert subsectors_of(ccnl) == {"travel", "parks"}


def test_the_clauses_of_the_sub_sector_replace_those_of_the_ccnl() -> None:
    """The injury by category, the reperibilità and the crew of the sub-sector."""
    own = InjuryRules(integration_rate=Decimal("0.75"), provenance=_CLAUSE)
    other = InjuryRules(integration_rate=Decimal(1), provenance=_CLAUSE)
    general = StandbyRules(turn_rate=_series("0.10"), in_tfr_base=True)
    standby = StandbyRules(turn_rate=_series("0.20"), in_tfr_base=True)
    crew = CrewCover(provenance=_CLAUSE)
    work = CCNLWorkRules(
        injury_rules_by_category={_OPERAIO: other},
        standby_rules=general,
        subsector_rules={
            "mill": SubsectorRules(
                injury_rules_by_category={_OPERAIO: own},
                standby_rules=standby,
                crew_cover=crew,
            ),
            "shop": SubsectorRules(),
        },
    )

    mill, shop = _in(work, "mill").work_rules, _in(work, "shop").work_rules
    assert mill is not None
    assert shop is not None
    assert mill.injury_rules_by_category == {_OPERAIO: own}
    assert (mill.standby_rules, mill.crew_cover) == (standby, crew)
    assert shop.injury_rules_by_category == {_OPERAIO: other}
    assert (shop.standby_rules, shop.crew_cover) == (general, None)


def test_the_commission_rules_of_one_sub_sector() -> None:
    """Industria turistica arts. 204 and 210: the travel firms alone."""
    pay = CommissionPay(provenance=_CLAUSE)
    guarantee = CommissionGuarantee(share=Decimal("1.05"), provenance=_CLAUSE)
    work = CCNLWorkRules(
        subsector_rules={
            "travel": SubsectorRules(commission_pay=pay, commission_guarantee=guarantee)
        }
    )

    travel, others = _in(work, "travel").work_rules, _in(work, None).work_rules

    assert travel is not None
    assert others is not None
    assert (travel.commission_pay, travel.commission_guarantee) == (pay, guarantee)
    assert (others.commission_pay, others.commission_guarantee) == (None, None)


def test_the_members_of_a_cooperative_mature_by_the_hour() -> None:
    """Logistica art. 61: ratei and ferie on the weekdays, ratei from 2025."""
    ccnl, _ = with_subsector(_LOGISTICA, "cooperazione_soci", _OPERAIO)
    ratei = ccnl.parameters.accrual_rule

    assert ratei is not None
    assert ratei.comparison is AccrualComparison.WEEKDAYS_SHARE
    assert ratei.previous == _LOGISTICA.parameters.accrual_rule
    assert ratei.previous is not None
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.leave_rules is not None
    ferie = ccnl.work_rules.leave_rules.ferie_accrual
    assert ferie is not None
    assert ferie.month_credit is MonthCredit.WEEKDAYS_SHARE


def test_the_hourly_minimum_of_the_sub_sector() -> None:
    """The quoted hourly minimum and its source, beside the bands of the category."""
    times = TimeSupplements(
        overtime_bands=(
            OvertimeBand(
                code="OT_WORKERS",
                description="workers",
                kind=TimeSupplementKind.PERCENTAGE,
                rate=_series("0.30"),
                applies_to_kinds=(WorkKind.WEEKDAY,),
                categories=(_OPERAIO,),
            ),
        )
    )
    minimum = {"1": _series("9.50")}
    work = CCNLWorkRules(
        time_supplements=times,
        subsector_rules={
            "farm": SubsectorRules(
                hourly_minimum_by_level=minimum, hourly_minimum_provenance=_CLAUSE
            ),
            "shop": SubsectorRules(hourly_minimum_provenance=_CLAUSE),
        },
    )

    farm, shop = _in(work, "farm").work_rules, _in(work, "shop").work_rules
    assert farm is not None
    assert shop is not None
    assert farm.time_supplements == times.model_copy(
        update={"hourly_minimum_by_level": minimum, "hourly_base_provenance": _CLAUSE}
    )
    assert shop.time_supplements == times


def test_a_track_of_every_sector_that_is_not_named_leaves() -> None:
    """The track of the mill replaces the general one, whatever its type."""
    percentage = _LOGISTICA.apprenticeship[0]
    general = ApprenticeshipUnderClassification(
        name="general",
        destination_levels=("3",),
        periods=({"months_from": 0, "months_until": None, "levels_below": 1},),  # type: ignore[arg-type]
    )
    mill = percentage.model_copy(update={"name": "mill", "subsectors": ("mill",)})
    work = CCNLWorkRules(subsector_rules={"mill": SubsectorRules()})
    ccnl = _LOGISTICA.model_copy(
        update={"work_rules": work, "apprenticeship": (general, mill)}
    )

    inside, _ = with_subsector(ccnl, "mill", _OPERAIO)
    outside, _ = with_subsector(ccnl, None, _OPERAIO)
    assert inside.apprenticeship == (mill,)
    assert outside.apprenticeship == (general,)


def test_the_ratei_count_the_fraction_of_a_month_by_the_sub_sector() -> None:
    """Its own rule, which is also the one before a clause by the hour."""
    own = ExtraMonthAccrualRule(
        min_days=15, comparison=AccrualComparison.AT_LEAST, provenance=_CLAUSE
    )

    def found(rules: SubsectorRules) -> ExtraMonthAccrualRule | None:
        work = CCNLWorkRules(subsector_rules={"a": rules})
        return _in(work, "a").parameters.accrual_rule

    by_hour = found(SubsectorRules(accrual_rule=own, accrual_by_hour=_CLAUSE))
    assert found(SubsectorRules(accrual_rule=own)) == own
    assert found(SubsectorRules()) == _LOGISTICA.parameters.accrual_rule
    assert by_hour is not None
    assert by_hour.previous == own
