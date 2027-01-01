"""Unit tests for the withholding plan used by a period calculation."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.balance.cash.account.models import EarningsYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.calendar.schedule.models import PayrollRunCount
from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.extra_month.schedule.rules import settlement_payment_date
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.withholding.plan import services
from italian_payroll_engine.withholding.plan.services import (
    resolve_withholding_schedule,
    slot_share,
    upcoming_recurring_gross,
    worked_slots,
)
from italian_payroll_engine.withholding.schedule.models import WithholdingSlot
from tests.integration.italian_payroll_engine.withholding.builders import (
    calendar_schedule,
    paid_before,
    paid_on_day,
)

if TYPE_CHECKING:
    from italian_payroll_engine.withholding.schedule.models import (
        WithholdingSchedule,
    )

_YEAR = 2026
_COOP_SOCIALI = "cooperative-sociali"
_HALF_FOURTEENTH = calendar_schedule(
    WorkCalendar.from_additional_months(_YEAR, Decimal("13.5"))
)


def _chain() -> MonthlyPayChain:
    return MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())


def _request(
    run: PayrollRun,
    paid_on: date,
    opening: PeriodState | None = None,
    schedule: WithholdingSchedule | None = None,
    planned: tuple[PaymentId, ...] | None = None,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=run.year, month=run.month),
        payment_date=paid_on,
        ccnl_id=_COOP_SOCIALI,
        level_code="D2",
        opening_state=opening or PeriodState.zero(),
        run=run,
        withholding_schedule=schedule,
        planned_payments=planned,
    )


def _resolve(request: PeriodCalculationRequest) -> WithholdingSchedule:
    ccnl = BundledKnowledgeRepository().load_ccnl(_COOP_SOCIALI)
    payment = PaymentId(request.run.identifier, request.payment_date)  # type: ignore[union-attr]
    competence = date(request.period_id.year, request.period_id.month, 1)
    return resolve_withholding_schedule(request, payment, ccnl, competence)


_LATE_DECEMBER = PayrollRun.regular(_YEAR, 12)


def _paid(payments: tuple[PaymentId, ...]) -> PeriodState:
    """Return the state after ``payments`` of 2026, with no amount.

    Returns:
        A state whose accrual and cash parts close ``payments``.
    """
    return PeriodState(
        accrual=EmploymentAccrualState(
            competence_runs=tuple(p.run_id for p in payments)
        ),
        cash=TaxCashState(tax_year=_YEAR, payments=payments),
    )


_PAID_LATE = date(_YEAR + 1, 1, 13)


class TestResolveWithholdingSchedule:
    """The period uses the requested schedule, else the payments of its year."""

    def test_requested_schedule_wins(self) -> None:
        """A schedule passed with the request is used unchanged."""
        requested = calendar_schedule(WorkCalendar(year=_YEAR))
        request = _request(PayrollRun.regular(_YEAR, 1), date(_YEAR, 1, 28))
        resolved = _resolve(replace(request, withholding_schedule=requested))
        assert resolved is requested

    def test_fractional_ccnl_default_has_one_slot_per_payslip(self) -> None:
        """Cooperative Sociali (13.5 months) defaults to 14 slots, not 13."""
        resolved = _resolve(_request(PayrollRun.regular(_YEAR, 1), date(_YEAR, 1, 28)))
        assert resolved == _HALF_FOURTEENTH
        assert resolved.run_count == PayrollRunCount(14)

    def test_late_december_takes_the_first_slot_of_the_next_year(self) -> None:
        """December 2026 paid on 13 January 2027 is the first of 15 payments."""
        resolved = _resolve(_request(_LATE_DECEMBER, _PAID_LATE))

        assert resolved.year == _YEAR + 1
        assert resolved.run_count == PayrollRunCount(15)
        assert resolved.slots[0].run == _LATE_DECEMBER

    def test_late_payment_already_closed_keeps_its_slot(self) -> None:
        """January 2027 sees the late December among the payments of 2027."""
        december = PaymentId(_LATE_DECEMBER.identifier, _PAID_LATE)
        opening = PeriodState(
            accrual=EmploymentAccrualState(competence_runs=(december.run_id,)),
            cash=TaxCashState(tax_year=_YEAR + 1, payments=(december,)),
        )
        january = PayrollRun.regular(_YEAR + 1, 1)

        resolved = _resolve(_request(january, date(_YEAR + 1, 1, 27), opening))

        assert [s.run for s in resolved.slots[:2]] == [_LATE_DECEMBER, january]
        assert resolved.run_count == PayrollRunCount(15)

    def test_a_tredicesima_before_december_leaves_december_projected(self) -> None:
        """Without a plan, the standard December salary is still to come."""
        thirteenth = PayrollRun.thirteenth(_YEAR, 12)
        opening = _paid(paid_before(_LATE_DECEMBER, Decimal("13.5")))
        payment = paid_on_day(thirteenth, 15)

        resolved = _resolve(_request(thirteenth, payment.payment_date, opening))
        position = resolved.position(payment, opening.cash.paid_runs)

        assert resolved.conguaglio.run_id == _LATE_DECEMBER.identifier
        assert (position.remaining, position.settles) == (2, False)

    def test_no_planned_payment_makes_the_tredicesima_the_conguaglio(self) -> None:
        """December paid on 13 January: the tredicesima is the last of 2026."""
        thirteenth = PayrollRun.thirteenth(_YEAR, 12)
        opening = _paid(paid_before(_LATE_DECEMBER, Decimal("13.5")))
        payment = paid_on_day(thirteenth, 15)
        request = _request(thirteenth, payment.payment_date, opening, planned=())

        resolved = _resolve(request)

        assert resolved.conguaglio == payment
        assert resolved.position(payment, opening.cash.paid_runs).settles

    def test_planned_payments_replace_the_projection(self) -> None:
        """A December paid on 12 January keeps the tredicesima from settling."""
        thirteenth = PayrollRun.thirteenth(_YEAR, 12)
        december = PaymentId(_LATE_DECEMBER.identifier, date(_YEAR + 1, 1, 12))
        request = _request(thirteenth, date(_YEAR, 12, 15), planned=(december,))

        resolved = _resolve(request)

        assert resolved.conguaglio == december
        assert resolved.year == _YEAR

    @pytest.mark.parametrize(
        "planned",
        [
            PaymentId(_LATE_DECEMBER.identifier, _PAID_LATE),
            paid_on_day(PayrollRun.thirteenth(_YEAR, 12), 15),
        ],
        ids=["another tax year", "the run itself"],
    )
    def test_rejects_a_planned_payment_that_cannot_follow(
        self, planned: PaymentId
    ) -> None:
        """A planned payment is of the tax year and of another run."""
        thirteenth = PayrollRun.thirteenth(_YEAR, 12)
        request = _request(thirteenth, date(_YEAR, 12, 15), planned=(planned,))

        with pytest.raises(InvalidInputError, match="cannot follow") as info:
            _resolve(request)

        assert (info.value.field, info.value.feature) == (
            "PeriodInput.planned_payments",
            "withholding_schedule",
        )

    def test_rejects_a_planned_payment_already_paid(self) -> None:
        """A run already paid is not planned again."""
        november = paid_on_day(PayrollRun.regular(_YEAR, 11))
        opening = PeriodState(
            accrual=EmploymentAccrualState(competence_runs=(november.run_id,)),
            cash=TaxCashState(tax_year=_YEAR, payments=(november,)),
        )
        thirteenth = PayrollRun.thirteenth(_YEAR, 12)
        request = _request(
            thirteenth, date(_YEAR, 12, 15), opening, planned=(november,)
        )

        with pytest.raises(InvalidInputError, match="cannot follow"):
            _resolve(request)


def test_projected_schedule_passes_employment_and_extra_month_keys(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The June fourteenth and December thirteenth use their own date rules."""
    employment = EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31))
    request = replace(
        _request(PayrollRun.regular(2026, 1), date(2026, 1, 27)),
        employment_period=employment,
    )
    calendar = Mock(wraps=standard_calendar)
    dates = Mock(wraps=settlement_payment_date)
    monkeypatch.setattr(services, "standard_calendar", calendar)
    monkeypatch.setattr(services, "settlement_payment_date", dates)

    resolved = _resolve(request)

    assert resolved.run_count == PayrollRunCount(14)
    assert calendar.call_args.args[1:] == (2026, date(2026, 1, 1), employment)
    assert {(c.args[1], c.args[2]) for c in dates.call_args_list} == {
        ("fourteenth", 6),
        ("thirteenth", 12),
    }


@pytest.mark.parametrize("advance", [False, True])
def test_projection_uses_only_the_matching_calendar_year_advance(advance: bool) -> None:
    """At €1,200 monthly, five twelfths give €500; the advance projects eleven."""
    kind = ExtraMonthKind.FOURTEENTH
    slot = WithholdingSlot(paid_on_day(PayrollRun.fourteenth(2026, 6), 25))
    regular = ExtraMonthSchedule(kind, "ordinary", 6, 7, Decimal("0.5"))
    wrong_month = ExtraMonthSchedule(kind, "other advance", 5, 1)
    matched = ExtraMonthSchedule(kind, "advance", 6, 1)
    schedules = (regular, wrong_month, matched) if advance else (regular, wrong_month)
    projected = upcoming_recurring_gross(
        MonthlyPayChain(Decimal(1200), Decimal(0), ()),
        (slot,),
        EmploymentPeriod(date(2026, 1, 17)),
        rule=MonthAccrualRule(min_days=16),
        extra_months=schedules,
    )
    assert projected == Decimal(1100 if advance else 500)


class TestUpcomingRecurringGross:
    """Upcoming slots are valued at the pay their run kind carries."""

    def test_first_slot_projects_the_rest_of_the_year(self) -> None:
        """11 regular months, half a fourteenth and a full thirteenth."""
        gross = upcoming_recurring_gross(_chain(), _HALF_FOURTEENTH.slots[1:])
        assert gross == Decimal(11 * 1000 + 500 + 1000)

    def test_a_prior_extra_month_reduces_only_the_fourteenth(self) -> None:
        """Studi art. 143: 400 already received lowers the fourteenth only.

        11 regular months + 1000 fourteenth + 1000 thirteenth = 13000; the
        offset leaves 600 of the fourteenth: 12600.  Unknown: 13000.
        """
        slots = calendar_schedule(
            WorkCalendar.from_additional_months(_YEAR, Decimal(14))
        ).slots[1:]
        rule = load_ccnl(
            "studi-professionali-confprofessioni"
        ).parameters.fourteenth_prior_extra_offset
        assert rule is not None
        full = upcoming_recurring_gross(_chain(), slots)
        offset = upcoming_recurring_gross(
            _chain(),
            slots,
            fourteenth_offset=rule,
            prior_extra_month_amount=Decimal(400),
        )
        unknown = upcoming_recurring_gross(_chain(), slots, fourteenth_offset=rule)
        assert (full, offset, unknown) == (
            Decimal(13000),
            Decimal(12600),
            Decimal(13000),
        )

    def test_a_later_hire_keeps_the_whole_fourteenth_with_seniority(self) -> None:
        """Hired in 2025, after the entry of art. 143: no offset applies.

        Each slot pays 1000 base + 50 seniority = 1050; 13 slots = 13650,
        although 400 of prior extra months is stated.
        """
        slots = calendar_schedule(
            WorkCalendar.from_additional_months(_YEAR, Decimal(14))
        ).slots[1:]
        rule = load_ccnl(
            "studi-professionali-confprofessioni"
        ).parameters.fourteenth_prior_extra_offset
        assert rule is not None
        chain = MonthlyPayChain(
            base=Decimal(1000), seniority=Decimal(50), allowances=()
        )
        gross = upcoming_recurring_gross(
            chain,
            slots,
            EmploymentPeriod(date(2025, 1, 1), None),
            fourteenth_offset=rule,
            prior_extra_month_amount=Decimal(400),
        )
        assert gross == Decimal(13650)

    def test_last_slot_has_nothing_upcoming(self) -> None:
        """On the last slot the projection adds nothing."""
        assert upcoming_recurring_gross(_chain(), ()) == 0

    def test_a_month_not_worked_is_left_out(self) -> None:
        """Every month but August: 10 regular months and 11/12 of a thirteenth.

        From January's run, 10 x 1000 + 916.67 = 10916.67.
        """
        slots = calendar_schedule(
            WorkCalendar.from_additional_months(_YEAR, Decimal(13))
        ).slots[1:]
        gross = upcoming_recurring_gross(
            _chain(), slots, pattern=WorkPattern(months=frozenset(range(1, 13)) - {8})
        )
        assert gross == Decimal("10916.67")

    def test_an_extra_month_is_paid_in_a_month_not_worked(self) -> None:
        """Worked from January to June: the thirteenth of December stays."""
        slots = calendar_schedule(
            WorkCalendar.from_additional_months(_YEAR, Decimal(13))
        ).slots[1:]
        worked = worked_slots(slots, WorkPattern(months=frozenset(range(1, 7))))
        assert [(s.run.run_kind, s.run.month) for s in worked] == [
            *(("regular", m) for m in range(2, 7)),
            ("thirteenth", 12),
        ]


def test_slot_share_divides_by_run_count() -> None:
    """An annual amount is split over the 14 payslips, not over 13.5."""
    assert slot_share(Decimal(1400), _HALF_FOURTEENTH.run_count.value) == Decimal(100)


def test_request_schedule_of_other_year_rejected() -> None:
    """A withholding schedule of another tax year is rejected."""
    with pytest.raises(InvalidInputError, match=r"withholding_schedule\.year"):
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=_YEAR, month=1),
            payment_date=date(_YEAR, 1, 28),
            ccnl_id=_COOP_SOCIALI,
            level_code="D2",
            withholding_schedule=calendar_schedule(WorkCalendar(year=_YEAR + 1)),
        )


def test_standalone_december_is_not_the_last_slot_with_half_fourteenth() -> None:
    """Without a schedule, December regular still leaves the tredicesima slot.

    With the twelve earlier payments identified, December is not the
    conguaglio: it withholds the tax of its own pay period (art. 23 c. 2
    lett. a) DPR 600/1973), not the balance of the year, which the
    tredicesima settles.
    """
    paid = _paid(paid_before(PayrollRun.regular(_YEAR, 12), Decimal("13.5")))
    opening = replace(
        paid,
        cash=replace(paid.cash, earnings=EarningsYtd(taxable=Decimal("18043.97"))),
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=_YEAR, month=12),
            payment_date=date(_YEAR, 12, 28),
            ccnl_id=_COOP_SOCIALI,
            level_code="D2",
            opening_state=opening,
            run=PayrollRun.regular(_YEAR, 12),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    tax = result.tax_computation
    assert tax.withholding_due > 0
    assert 0 < tax.ordinary_tax < tax.withholding_due
