"""Competence-year payment ordering and withholding schedules."""

from __future__ import annotations

import inspect
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any
from unittest.mock import Mock, call, sentinel

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.cash.account.models import TaxYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence import services
from italian_payroll_engine.year.payment.sequence.services import (
    Engine,
    compute_payments,
)
from italian_payroll_engine.year.payment.services import prepare_year
from tests.integration.italian_payroll_engine.year.coverage.test_services import _plan
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.year.payment.services import PlannedPayment


def _sent_to_compute(compute: Mock) -> dict[str, Any]:
    """Name what the mock received after the signature of ``compute_payments``.

    Returns:
        The arguments of the last call, by parameter name.
    """
    signature = inspect.signature(compute_payments)
    return signature.bind(*compute.call_args.args, **compute.call_args.kwargs).arguments


def test_unidentified_opening_totals_report_opening_field() -> None:
    """An opening with unidentifiable earnings names the opening-state field."""
    state = fresh_tax_year(2026)
    earnings = replace(state.cash.earnings, gross=Decimal(100))
    state = replace(state, cash=replace(state.cash, earnings=earnings))
    with pytest.raises(InvalidInputError) as error:
        services.calculate_competence_year(
            year(commercio_l4(), opening_state=state),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
    assert error.value.field == "CompetenceYearPlan.opening_state"


def test_reversed_payment_order_reports_payment_dates_field() -> None:
    """A payment sequence reversing competence months names the dates field."""
    plan = year(commercio_l4(), payment_dates={"2026-01-regular": date(2026, 3, 1)})
    with pytest.raises(InvalidInputError) as error:
        services.calculate_competence_year(
            plan, repo=bundled_repository(), resolver=bundled_policies()
        )
    assert error.value.field == "CompetenceYearPlan.payment_dates"


@pytest.mark.parametrize(
    "employment_period",
    [None, EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31))],
    ids=["several-payments", "one-payment"],
)
def test_future_opening_rejects_unclosed_earlier_payments(
    employment_period: EmploymentPeriod | None,
) -> None:
    """A later opening cannot omit even one payment in the earlier tax year."""
    employment = (
        commercio_l4() if employment_period is None else commercio_l4(employment_period)
    )
    plan = year(employment, opening_state=fresh_tax_year(2027))
    with pytest.raises(InvalidInputError, match="not closed") as error:
        services.calculate_competence_year(
            plan, repo=bundled_repository(), resolver=bundled_policies()
        )
    assert error.value.field == "CompetenceYearPlan.opening_state"
    assert error.value.feature == "tax_year"


def test_result_preserves_opening_when_no_runs_computed() -> None:
    """An empty calculation retains the supplied opening state."""
    opening = fresh_tax_year(2026)
    result = services.calculate_competence_year(
        year(commercio_l4(), opening_state=opening),
        repo=bundled_repository(),
        resolver=bundled_policies(),
        limit=0,
    )
    assert result.opening_state == opening
    assert result.closing_state == opening


def test_result_records_requested_year_and_calendar() -> None:
    """The result identifies the competence year and its resolved calendar."""
    result = services.calculate_competence_year(
        year(commercio_l4()),
        repo=bundled_repository(),
        resolver=bundled_policies(),
        bundle_version="bundle-7",
        limit=0,
    )
    assert result.year == 2026
    assert result.calendar.year == 2026
    assert result.bundle_version == "bundle-7"


def test_result_preserves_calendar_override() -> None:
    """The accepted override and its reason remain visible on the year."""
    override = CalendarOverride(
        calendar=WorkCalendar.from_additional_months(2026, 14),
        reason=CalendarOverrideReason.PAYMENT_MONTH,
        note="calendar choice",
    )
    plan = replace(year(commercio_l4()), calendar_override=override)
    result = services.calculate_competence_year(
        plan,
        repo=bundled_repository(),
        resolver=bundled_policies(),
        limit=0,
    )
    assert result.calendar_override == override
    assert result.calendar == override.calendar


def test_result_reports_uncovered_payments() -> None:
    """The two months before the salary table remain uncovered on the result."""
    result = services.calculate_competence_year(
        _plan(),
        repo=bundled_repository(),
        resolver=bundled_policies(),
        limit=0,
    )
    assert [u.payment.competence.month for u in result.uncovered_runs] == [1, 2]
    assert len(result.coverage.uncovered) == 2


def test_a_resumed_year_does_not_compute_an_already_closed_payment() -> None:
    """The January payment already closed in 2026 is not repeated in either year."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31)))
    plan = replace(year(employment), payment_day=27)
    repo = bundled_repository()
    prepared = prepare_year(plan, repo)
    (planned,) = prepared.payments
    assert planned.payment.payment_date == date(2026, 1, 27)
    accrual = EmploymentAccrualState(competence_runs=(planned.payment.run_id,))
    opening = PeriodState(accrual=accrual, cash=TaxCashState(tax_year=2027))
    result = services.calculate_competence_year(
        replace(plan, opening_state=opening), repo=repo, resolver=bundled_policies()
    )
    assert result.period_results == ()
    assert result.closing_state == opening


def test_moving_to_the_next_tax_year_clears_the_settled_cash_year() -> None:
    """Advance across the tax year boundary without reopening the closed run."""
    plan = year(commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31))))
    prepared = prepare_year(plan, bundled_repository())
    (planned,) = prepared.payments
    payment = planned.payment
    accrual = EmploymentAccrualState(competence_runs=(payment.run_id,))
    state = PeriodState(
        accrual=accrual,
        cash=TaxCashState(
            tax_year=2026,
            payments=(payment,),
            conguaglio=payment,
            tax=TaxYtd(irpef=Decimal(71)),
        ),
    )
    assert services._open_tax_year(state, 2026, prepared) is state
    next_year = services._open_tax_year(state, 2027, prepared)
    assert next_year == PeriodState(accrual=accrual, cash=TaxCashState(tax_year=2027))


def test_late_payment_projects_only_employed_months_in_its_tax_year() -> None:
    """A December payment after Jan 12 projects Jan to Mar, before termination."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 12, 1), date(2027, 3, 31)))
    plan = replace(
        year(
            employment,
            payment_dates={
                "2026-12-regular": date(2027, 1, 13),
            },
        ),
        payment_day=26,
    )
    prepared = prepare_year(plan, bundled_repository())
    pending = tuple(p for p in prepared.payments if p.payment.tax_year == 2027)
    assert tuple(p.run.run_id for p in pending) == ("2026-12-regular",)
    slots = services._projection(prepared, pending)
    assert [
        (str(slot.payment.run_id), slot.payment.payment_date, slot.pay_fraction)
        for slot in slots
    ] == [
        ("2027-01-regular", date(2027, 1, 26), Decimal(1)),
        ("2027-02-regular", date(2027, 2, 26), Decimal(1)),
        ("2027-03-regular", date(2027, 3, 26), Decimal(1)),
    ]


def test_late_payment_projects_entitlement_from_first_day_of_competence() -> None:
    """Keep the half fourteenth due under the rule in force on 1 December."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 12, 1), date(2027, 6, 30)))
    plan = year(employment, payment_dates={"2026-12-regular": date(2027, 1, 13)})
    prepared = prepare_year(plan, bundled_repository())
    pending = tuple(p for p in prepared.payments if p.payment.tax_year == 2027)
    months = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1),
                valid_until=date(2026, 12, 1),
                value=Decimal(14),
            ),
            ValidityPeriod(
                valid_from=date(2026, 12, 1),
                valid_until=date(2026, 12, 2),
                value=Decimal("13.5"),
            ),
            ValidityPeriod(
                valid_from=date(2026, 12, 2), valid_until=None, value=Decimal(13)
            ),
        )
    )
    parameters = prepared.ccnl.parameters.model_copy(
        update={"additional_months": months}
    )
    ccnl = prepared.ccnl.model_copy(update={"parameters": parameters})

    slots = services._projection(replace(prepared, ccnl=ccnl), pending)

    assert [
        (str(slot.payment.run_id), slot.pay_fraction)
        for slot in slots
        if slot.run.run_kind.value != "regular"
    ] == [("2027-06-fourteenth", Decimal("0.5"))]


def test_year_passes_requested_engine_configuration_to_payment_boundary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Keep knowledge, policies, version and mode for the payment calculation."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31)))
    repo, resolver = bundled_repository(), bundled_policies()
    compute = Mock(return_value=(Mock(closing_state=fresh_tax_year(2026)),))
    monkeypatch.setattr(services, "compute_payments", compute)

    services.calculate_competence_year(
        year(employment),
        repo=repo,
        resolver=resolver,
        bundle_version="bundle-7",
        mode=EngineMode.OPERATIONAL,
    )

    sent = _sent_to_compute(compute)
    assert sent["engine"] == Engine(repo, resolver, "bundle-7", EngineMode.OPERATIONAL)


@pytest.mark.parametrize(
    ("limit", "own_count", "late_count", "closed_own"),
    [
        (None, 3, 2, False),
        (0, 0, 0, False),
        (1, 1, 0, False),
        (2, 2, 0, False),
        (3, 3, 0, False),
        (4, 3, 1, False),
        (5, 3, 2, False),
        (6, 3, 2, False),
        (1, 0, 1, True),
    ],
)
def test_only_pending_payments_consume_the_limit_across_tax_years(
    monkeypatch: pytest.MonkeyPatch,
    limit: int | None,
    own_count: int,
    late_count: int,
    *,
    closed_own: bool,
) -> None:
    """Schedule all pending runs before limiting; project only the later year."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 9, 1), date(2027, 3, 31)))
    plan = year(
        employment,
        payment_dates={
            "2026-12-regular": date(2027, 1, 20),
            "2026-12-thirteenth": date(2027, 1, 20),
        },
    )
    repo = bundled_repository()
    engine = Engine(repo, bundled_policies(), "bundle-7", EngineMode.OPERATIONAL)
    prepared = prepare_year(plan, repo)
    sep_pay, oct_pay, nov_pay, dec_pay, thirteenth = prepared.payments
    own, late = (sep_pay, oct_pay, nov_pay), (dec_pay, thirteenth)

    def own_state(*payments: PlannedPayment) -> PeriodState:
        return PeriodState(
            accrual=EmploymentAccrualState(
                competence_runs=tuple(p.payment.run_id for p in payments)
            ),
            cash=TaxCashState(
                tax_year=2026, payments=tuple(p.payment for p in payments)
            ),
        )

    nov_close = own_state(*own)
    opening = nov_close if closed_own else own_state()
    next_opening = replace(nov_close, cash=TaxCashState(tax_year=2027))
    september = Mock(name="september", closing_state=own_state(sep_pay))
    october = Mock(name="october", closing_state=own_state(sep_pay, oct_pay))
    november = Mock(name="november", closing_state=nov_close)
    december = Mock(name="december", closing_state=sentinel.december_close)
    extra = Mock(name="thirteenth", closing_state=sentinel.thirteenth_close)
    own_results = (september, october, november)[:own_count]
    late_results = (december, extra)[:late_count]
    steps = Mock()
    steps.open_year.side_effect = [opening, next_opening]
    steps.pending.side_effect = [() if closed_own else own, late]
    projected = (sentinel.january_slot, sentinel.february_slot)
    steps.project.return_value = projected
    steps.schedule.side_effect = (
        [sentinel.late_schedule]
        if closed_own
        else [sentinel.own_schedule, sentinel.late_schedule]
    )
    steps.compute.side_effect = [runs for runs in (own_results, late_results) if runs]
    for name, step in (
        ("_open_tax_year", steps.open_year),
        ("tax_year_payments", steps.pending),
        ("_projection", steps.project),
        ("tax_year_schedule", steps.schedule),
        ("compute_payments", steps.compute),
    ):
        monkeypatch.setattr(services, name, step)

    result = services._computed(prepared, [2026, 2027], opening, engine, limit)

    expected = []
    if own_count or closed_own:
        expected += [
            call.open_year(opening, 2026, prepared),
            call.pending((prepared,), 2026, opening),
        ]
    if own_count:
        expected += [
            call.schedule(2026, opening, own, ()),
            call.compute(own[:own_count], sentinel.own_schedule, opening, engine),
        ]
    if late_count:
        expected += [
            call.open_year(nov_close, 2027, prepared),
            call.pending((prepared,), 2027, next_opening),
            call.project(prepared, late),
            call.schedule(2027, next_opening, late, projected),
            call.compute(
                late[:late_count], sentinel.late_schedule, next_opening, engine
            ),
        ]
    assert steps.mock_calls == expected
    assert result == (*own_results, *late_results)


def test_resuming_later_tax_year_keeps_its_pending_payments(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Skip the previous tax year, not the late December run still to pay."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 11, 1), date(2026, 12, 31)))
    plan = year(employment, payment_dates={"2026-12-regular": date(2027, 1, 13)})
    repo = bundled_repository()
    prepared = prepare_year(plan, repo)
    opening = replace(
        fresh_tax_year(2027),
        accrual=EmploymentAccrualState(
            competence_runs=tuple(
                p.payment.run_id
                for p in prepared.payments
                if p.payment.tax_year == 2026
            ),
        ),
    )
    december = Mock(closing_state=opening)
    compute = Mock(return_value=(december,))
    monkeypatch.setattr(services, "compute_payments", compute)

    result = services.calculate_competence_year(
        replace(plan, opening_state=opening), repo=repo, resolver=bundled_policies()
    )

    assert result.period_results == (december,)
    compute.assert_called_once()
    sent = _sent_to_compute(compute)
    assert [(str(p.payment.run_id), p.payment.tax_year) for p in sent["payments"]] == [
        ("2026-12-regular", 2027)
    ]
    assert sent["opening"] == opening
