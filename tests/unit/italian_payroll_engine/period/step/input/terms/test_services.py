"""The event terms carry the pay and rules of the run and its dated stretches."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    OvertimeEvent,
    SicknessEpisode,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import (
    availability_terms,
    event_hourly_terms,
    event_sickness_terms,
    presence_terms,
    standby_terms,
    stretch_terms,
    travel_terms,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.pay.reference.minimum.rules import NetPayReference
from italian_payroll_engine.working_time.inputs import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.allocation.stretch.services import DayTerms
    from italian_payroll_engine.period.context.services import RunContext

_MARCH = date(2026, 3, 1)
_DAY = date(2026, 3, 10)
_COMMERCE = "commercio-confcommercio"
_STUDI = "studi-professionali-confprofessioni"
_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))
_TRIP = TravelAllowanceEvent(_DAY, 1, True, "none", daily_amount=Decimal(60))


class _AmendedRepository(BundledKnowledgeRepository):
    """Use a supplied agreement with the bundled national rules."""

    def __init__(self, ccnl: CCNL) -> None:
        super().__init__()
        self._ccnl = ccnl

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load the agreement for its own identifier.

        Returns:
            The supplied agreement.
        """
        assert ccnl_id == self._ccnl.meta.ccnl_id
        return self._ccnl


@pytest.mark.parametrize(
    ("top_up", "worked_month", "expected"),
    [
        ("91.61", True, NetPayReference(Decimal("1510.49"), Decimal("1511.38"), True)),
        ("91.61", False, None),
        ("91.62", True, None),
        ("100", True, None),
    ],
)
def test_sickness_comparator_uses_the_minimum_of_the_worked_month(
    top_up: str,
    *,
    worked_month: bool,
    expected: NetPayReference | None,
) -> None:
    """58.13 x 26 rounds to 1,511; gross 1,510.50 already rounds there."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(60)),
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        events=(SicknessEpisode("march", date(2026, 3, 2), date(2026, 3, 13)),),
        individual_elements=(IndividualElement("superminimo", Decimal(top_up)),),
    )
    agreement = bundled_repository().load_ccnl(request.ccnl_id)
    work = agreement.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    sick = work.sickness_rules.model_copy(update={"net_worked_month": worked_month})
    amended = agreement.model_copy(
        update={"work_rules": work.model_copy(update={"sickness_rules": sick})}
    )
    ctx = build_context(request, _AmendedRepository(amended), bundled_policies())
    assert event_sickness_terms(ctx).net_reference == expected


@pytest.mark.parametrize("hourly_rate", [None, Decimal("7.45")])
def test_presence_level_rejects_overtime_even_with_a_caller_rate(
    hourly_rate: Decimal | None,
) -> None:
    """Domestic CCNL art. 11 c. 2: activity during presence must be presence work."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="lavoro-domestico-convivente",
        level_code="PRESENZA_NOTTE",
        employer=EmployerProfile(headcount=Headcount(1)),
        weekly_hours=WeeklyHours(Decimal(30)),
        contributable_hours=ContributableHours(Decimal(130)),
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(2), hourly_rate=hourly_rate),),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    with pytest.raises(InvalidInputError) as error:
        presence_terms(ctx)
    assert (error.value.feature, error.value.field) == (
        "overtime",
        "PeriodFacts.events",
    )
    assert str(error.value) == (
        "level PRESENZA_NOTTE is paid for a presence: the work asked for in it is "
        "not overtime, state it as a PresenceWorkEvent"
    )


@pytest.mark.parametrize("work_rules_present", [False, True])
def test_terms_use_competence_year_without_a_named_ruleset(
    *,
    work_rules_present: bool,
) -> None:
    """Optional work rules may be absent; unnamed rulesets use the competence year."""
    ccnl = bundled_repository().load_ccnl(_STUDI)
    ccnl = ccnl.model_copy(
        update={
            "ruleset": None,
            "work_rules": ccnl.work_rules if work_rules_present else None,
        }
    )
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 4, 10),
        ccnl_id=_STUDI,
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
    )
    ctx = build_context(request, _AmendedRepository(ccnl), bundled_policies())

    availability = availability_terms(ctx)
    presence = presence_terms(ctx)
    standby = standby_terms(ctx)
    travel = travel_terms(ctx)
    for terms in (availability, presence, standby):
        assert (terms.ruleset, terms.version) == (f"ccnl/{_STUDI}", "2026")
    assert travel.ruleset == f"ccnl/{_STUDI}"
    if not work_rules_present:
        assert availability.rule is None
        assert presence.rule is None
        assert standby.rules is None
        assert travel.rules is None


@pytest.mark.parametrize(("own_months", "expected"), [(None, 14), (13, 13)])
def test_availability_uses_its_own_payment_count_before_the_agreement_default(
    own_months: int | None, expected: int
) -> None:
    """Studi art. 58 uses 14 payments unless the availability clause sets its own."""
    ccnl = bundled_repository().load_ccnl(_STUDI)
    work = ccnl.work_rules
    assert work is not None
    rule = work.intermittent_availability
    assert rule is not None
    months = (
        None
        if own_months is None
        else TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=_MARCH, valid_until=None, value=Decimal(own_months)
                ),
            )
        )
    )
    work = work.model_copy(
        update={
            "intermittent_availability": rule.model_copy(
                update={"monthly_payments": months}
            )
        }
    )
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id=_STUDI,
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
    )
    ctx = build_context(
        request,
        _AmendedRepository(ccnl.model_copy(update={"work_rules": work})),
        bundled_policies(),
    )

    terms = availability_terms(ctx)
    assert terms.months is not None
    assert terms.months.value_at(_DAY) == expected


@pytest.mark.parametrize(("month", "paid"), [(3, False), (11, True)])
def test_event_hourly_terms_mark_a_paid_sunday_holiday(
    month: int, *, paid: bool
) -> None:
    """Commercio pays a quota for 1 November 2026 (Sunday), but none in March."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 27),
        ccnl_id=_COMMERCE,
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert event_hourly_terms(ctx).holiday_paid is paid


@pytest.fixture
def cashier() -> RunContext:
    """Build the March context of a cashier.

    Returns:
        The run context at level 4 with one seniority increment.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id=_COMMERCE,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"cassiere"}),
        employer=EmployerProfile(
            headcount=Headcount(10),
            subsector="sosta_parcheggi",
            legacy_section_applicable=False,
            provincial_pay_element=False,
        ),
        seniority=SeniorityFact(36, _MARCH, SenioritySource.PAYSLIP),
        individual_elements=(IndividualElement("superminimo", Decimal(50)),),
        events=(OvertimeEvent(_DAY, Decimal(1)), _TRIP),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_travel_monthly_bases_distinguish_minimum_normal_and_effective_pay(
    cashier: RunContext,
) -> None:
    """Commercio IV: 1257.46 + 20.66 scatto; art. 179 pay also takes allowances."""
    terms = travel_terms(cashier)

    assert terms.monthly("minimum") == Decimal("1257.46")
    assert terms.monthly("normal") == Decimal("1278.12")
    # Contingenza/EDR 524.22, national third element 2.07, cashier 62.87.
    assert terms.monthly("pay") == Decimal("1867.28")
    assert terms.monthly("pay", excluded=("IND_CASSA",)) == Decimal("1804.41")
    assert terms.superminimi == Decimal(50)


def test_travel_terms_carry_the_selectors_of_the_contractual_allowance(
    cashier: RunContext,
) -> None:
    """The allowance can vary by section, subsector, role, category or level."""
    terms = travel_terms(cashier)

    assert terms.ruleset == "ccnl/commercio-confcommercio"
    assert terms.legacy is False
    assert terms.subsector == "sosta_parcheggi"
    assert terms.roles == frozenset({"cassiere"})
    assert terms.category is WorkerCategory.IMPIEGATO
    assert terms.level_code == "4"
    rules = terms.resolved(_DAY)
    assert rules is not None
    assert rules.daily_share is not None
    assert rules.daily_share.rate == 2  # Art. 179 doubles the daily quota.


def test_travel_terms_keep_only_trips_for_the_monthly_count(
    cashier: RunContext,
) -> None:
    """The trip is kept and the overtime is not counted as travel."""
    assert travel_terms(cashier).events == (_TRIP,)


def test_travel_terms_include_the_hourly_basis_of_the_level(
    cashier: RunContext,
) -> None:
    """An hourly travel allowance needs the hourly terms as well as monthly pay."""
    hourly = travel_terms(cashier).hourly
    assert hourly is not None
    assert hourly.level_code == "4"


def test_standby_terms_select_the_workers_level(cashier: RunContext) -> None:
    """The parking-sector band is selected at the employee's level IV."""
    terms = standby_terms(cashier)
    assert terms.level_code == "4"
    assert terms.rules is not None


def test_stretch_terms_are_absent_for_an_unchanged_month(cashier: RunContext) -> None:
    """The run's own terms suffice when level and hours hold all month."""
    assert stretch_terms(cashier) is None


@pytest.fixture
def before_change() -> DayTerms:
    """Build a Terme month that closes at full-time level 6.

    Returns:
        The first stretch's terms at half-time level 4.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="aziende-termali-federterme",
        level_code="6",
        employer=EmployerProfile(headcount=Headcount(10)),
        roles=frozenset(),
        weekly_hours=_FULL,
        full_time_weekly_hours=_FULL,
        month_segments=(
            MonthSegment(_MARCH, "4", _HALF),
            MonthSegment(date(2026, 3, 16), "6", _FULL),
        ),
        events=(
            OvertimeEvent(date(2026, 3, 15), Decimal(2), kind=OvertimeKind.REST_DAY),
        ),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    terms = stretch_terms(ctx)
    assert terms is not None
    return terms.terms_of(
        0, terms.chains.stretches[0][1], terms.chains.full_stretches[0]
    )


def test_stretch_hourly_terms_use_the_hours_in_force(before_change: DayTerms) -> None:
    """The first stretch is half time (20 of 40), even though March closes at 40."""
    assert before_change.hourly.day_share == Decimal("0.5")
    assert before_change.hourly.part_time is True


def test_stretch_hourly_terms_reload_the_premium_columns(
    before_change: DayTerms,
) -> None:
    """Terme art. 24: level 4 needs both columns; closing level 6 is operaio only."""
    assert before_change.hourly.level_code == "4"
    operaio, impiegato = before_change.hourly.by_category
    assert operaio.category is WorkerCategory.OPERAIO
    assert impiegato.category is WorkerCategory.IMPIEGATO
    assert "OT_FESTIVO_OPERAI" in {band.code for band in operaio.overtime}
    assert "OT_FESTIVO_IMPIEGATI" in {band.code for band in impiegato.overtime}


def test_stretch_overtime_terms_carry_the_band_of_the_run(
    before_change: DayTerms,
) -> None:
    """Terme art. 24 gives ordinary weekday overtime its own band."""
    assert "OT_DIURNO" in {band.code for band in before_change.overtime_bands.bands}


def test_stretch_standby_terms_carry_the_level_in_force(
    before_change: DayTerms,
) -> None:
    """A standby band would be selected at level 4, not the closing level 6."""
    assert before_change.standby.level_code == "4"


def test_stretch_availability_terms_carry_the_cash_pay_in_force(
    before_change: DayTerms,
) -> None:
    """Terme level 4: half of 1056.20 minimum + 514.86 contingenza + 10.32 EDR."""
    assert before_change.availability.monthly_pay == Decimal("790.69")


def test_stretch_travel_terms_carry_the_minimum_in_force(
    before_change: DayTerms,
) -> None:
    """The half-time minimum is half of 1056.20 from the December 2025 table."""
    assert before_change.travel.monthly_minimum == Decimal("528.10")
