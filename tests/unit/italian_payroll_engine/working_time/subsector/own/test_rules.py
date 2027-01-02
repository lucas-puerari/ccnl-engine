"""Contract parameters and work rules set by a sub-sector."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.fourteenth.models import (
    FourteenthHours,
    HeadcountMonths,
)
from italian_payroll_engine.compensation.hardship.models import (
    HardshipAllowances,
    HardshipItem,
)
from italian_payroll_engine.compensation.models import CCNLParameters
from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.seniority.models import (
    PromotionRepricing,
    SeniorityIncrements,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.models import NoticeRules
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from italian_payroll_engine.working_time.subsector.own.rules import (
    own_months,
    own_parameters,
    own_work_rules,
)

_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_REPRICE_ON_PROMOTION = PromotionRepricing(at_next_increment=False, provenance=_CLAUSE)
_KEEP_MATURED = PromotionRepricing(
    at_next_increment=False, kept_fixed=True, provenance=_CLAUSE
)


def _constant(value: int) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
            ),
        )
    )


@pytest.fixture
def parameters() -> CCNLParameters:
    """Build a contract's parameters for the sub-sector to override.

    Returns:
        Parameters with one level earning up to five two-year increments.
    """
    return CCNLParameters(
        hourly_divisor=_constant(173),
        additional_months=_constant(13),
        seniority_increments=SeniorityIncrements(
            cadence_months=24,
            maximum_count=5,
            amount_by_level={"A": _constant(20)},
            on_promotion=_REPRICE_ON_PROMOTION,
        ),
    )


@pytest.mark.parametrize(
    "promotion",
    [
        pytest.param(_KEEP_MATURED, id="keeps-matured"),
        pytest.param(None, id="no-override"),
    ],
)
def test_subsector_can_replace_only_the_promotion_clause(
    parameters: CCNLParameters, promotion: PromotionRepricing | None
) -> None:
    """The sub-sector may keep matured increments without changing their scale."""
    changes = own_parameters(
        parameters, SubsectorRules(seniority_on_promotion=promotion), None
    )

    if promotion is None:
        assert "seniority_increments" not in changes
    else:
        increments = changes["seniority_increments"]
        assert isinstance(increments, SeniorityIncrements)
        assert increments.on_promotion == _KEEP_MATURED
        assert increments.cadence_months == 24
        assert increments.maximum_count == 5
        assert increments.amount_by_level == {"A": _constant(20)}


def test_subsector_can_set_its_own_hardship_allowance(
    parameters: CCNLParameters,
) -> None:
    """The rates belong to the contract's hardship parameter."""
    hardship = HardshipAllowances(
        items=(
            HardshipItem(code="cold", description="Cold work", rate=Decimal("0.10")),
        ),
        provenance=_CLAUSE,
    )

    changes = own_parameters(parameters, SubsectorRules(hardship=hardship), None)

    assert changes["hardship"] == hardship


@pytest.mark.parametrize(
    ("field", "clause"),
    [
        pytest.param(
            "sunday_holidays",
            SundayHolidayPay(holidays=("11-01",), provenance=_CLAUSE),
            id="sunday-holidays",
        ),
        pytest.param(
            "notice",
            NoticeRules(
                bands=(
                    NoticeBand(
                        levels=("A",), causes=(TerminationCause.DISMISSAL,), days=15
                    ),
                ),
                provenance=_CLAUSE,
            ),
            id="notice",
        ),
        pytest.param("monthly_extra_months", _CLAUSE, id="monthly-extra-months"),
    ],
)
def test_subsector_uses_its_own_work_clause(
    field: str, clause: SundayHolidayPay | NoticeRules | RuleProvenance
) -> None:
    """A clause supplied by the sub-sector becomes part of the work rules."""
    rules = SubsectorRules.model_validate({field: clause})

    work = own_work_rules(CCNLWorkRules(), rules, None)

    assert getattr(work, field) == clause


_LONGER = FourteenthHours(
    hours=Decimal(226), month_hours=Decimal(174), provenance=_CLAUSE
)
_SIZED = SubsectorRules(
    additional_months=_constant(14),
    additional_months_by_headcount=(HeadcountMonths(up_to=10, months=_constant(13)),),
)


def test_subsector_can_set_the_hours_of_its_quattordicesima(
    parameters: CCNLParameters,
) -> None:
    """The clause becomes a parameter of the run; without one it stays out."""
    changes = own_parameters(parameters, SubsectorRules(fourteenth_hours=_LONGER), None)

    assert changes == {"fourteenth_hours": _LONGER}
    assert own_parameters(parameters, SubsectorRules(), None) == {}


@pytest.mark.parametrize(
    ("headcount", "months"), [(10, 13), (11, 14), (None, 14)], ids=str
)
def test_the_size_of_the_employer_sets_the_monthly_payments(
    parameters: CCNLParameters, headcount: int | None, months: int
) -> None:
    """Outside the sizes, or without one, those of the whole sub-sector."""
    changes = own_parameters(parameters, _SIZED, None, headcount)

    assert changes == {"additional_months": _constant(months)}
    assert own_months(_SIZED, headcount) == _constant(months)


def test_a_subsector_without_payments_of_its_own_keeps_the_agreement() -> None:
    """Nothing to replace."""
    assert own_months(SubsectorRules(), 5) is None


def test_subsector_sets_its_own_maternity_and_injury() -> None:
    """Each replaces that of the CCNL alone, and the injury of its legacy section."""
    injury = InjuryRules(provenance=_CLAUSE)
    own_injury = InjuryRules(integration_rate=Decimal(1), provenance=_CLAUSE)
    maternity = MaternityRules(provenance=_CLAUSE)
    own_maternity = MaternityRules(
        integration_rate=Decimal(1), integration_whole_leave=True, provenance=_CLAUSE
    )
    ccnl = InsuredAbsenceRules(
        maternity=maternity, injury=injury, legacy_section_injury=injury
    )
    work = CCNLWorkRules(insured_absence=ccnl)

    assert own_work_rules(work, SubsectorRules(), None).insured_absence == ccnl
    assert own_work_rules(
        work, SubsectorRules(maternity=own_maternity), None
    ).insured_absence == ccnl.model_copy(update={"maternity": own_maternity})
    assert own_work_rules(
        work, SubsectorRules(injury_rules=own_injury), None
    ).insured_absence == InsuredAbsenceRules(maternity=maternity, injury=own_injury)
    assert own_work_rules(
        work, SubsectorRules(injury_rules=own_injury, maternity=own_maternity), None
    ).insured_absence == InsuredAbsenceRules(maternity=own_maternity, injury=own_injury)


def test_a_ccnl_without_insured_absences_takes_none_from_a_subsector() -> None:
    """Nothing to replace: the run has the law alone."""
    rules = SubsectorRules(maternity=MaternityRules(provenance=_CLAUSE))
    assert own_work_rules(CCNLWorkRules(), rules, None).insured_absence is None
