"""What a run with absences taxes at 5%: Turismo Federalberghi, level 4.

The minimo of July 2026 is 1,695.69 and 145.00 of it is the renewal of 5 July
2024 (1,550.69 before it).  A day is 1/26 of the pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.compensation.renewal_minimum.borne.services import settled_renewal
from ccnl_engine.events import (
    AbsenceEvent,
    LeaveBucket,
    MaternityLeaveEvent,
    SicknessEpisode,
)
from ccnl_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    SubstituteTaxRegime,
    WeeklyHours,
    WorkerCategory,
)
from ccnl_engine.pay_item.facade import AbsenceDeduction, CompetencePeriod
from ccnl_engine.period.context.request.services import build_context
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import bundled_policies, bundled_repository
from ccnl_engine.results import AccountKind
from ccnl_engine.run.types import PeriodId
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision
    from ccnl_engine.period.results import PeriodResult

_D = Decimal
_HIRED = date(2025, 1, 1)
_INCOME = _D(30000)
_NO_PAY = AbsenceEvent(
    date(2026, 7, 1), _D(184), end_date=date(2026, 7, 31), no_pay_due=True
)
_FIVE_DAYS = AbsenceEvent(
    date(2026, 7, 6), _D(40), end_date=date(2026, 7, 10), working_days=5
)
_SICK = SicknessEpisode("s", date(2026, 7, 6), date(2026, 7, 19))
_MATERNITY = MaternityLeaveEvent(date(2026, 6, 2), date(2026, 11, 2))

type _Event = AbsenceEvent | MaternityLeaveEvent | SicknessEpisode


def _july(
    *events: _Event,
    waived: bool = False,
    ccnl: str = "turismo-federalberghi",
    level: str = "4",
) -> PeriodResult:
    waivers = frozenset({SubstituteTaxRegime.RINNOVO}) if waived else frozenset()
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 28),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                sector=EmploymentSector.PRIVATE,
                weekly_hours=WeeklyHours(_D(40)),
                full_time_weekly_hours=WeeklyHours(_D(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            prior_year=PriorYearTaxFacts(
                employment_income=_INCOME, waived_regimes=waivers
            ),
            facts=PeriodFacts(events=events),
        )
    )


def _decision(result: PeriodResult) -> CalculationDecision:
    (found,) = (d for d in result.decisions if d.capability == "rinnovo_substitute_tax")
    return found


@pytest.mark.parametrize(
    ("events", "taxed", "tax"),
    [
        ((), "145.00", "7.25"),
        # 145 x 21/26.
        ((_FIVE_DAYS,), "117.12", "5.86"),
        # 12 days of 26 are 782.63; the employer pays 115.01 and 195.66:
        # 145 x (1,695.69 - 471.96) / 1,695.69.
        ((_SICK,), "104.64", "5.23"),
        # INPS pays the month alone.
        ((_MATERNITY,), "0.00", "0.00"),
        ((_NO_PAY,), "0.00", "0.00"),
    ],
)
def test_every_amount_of_the_run_follows_the_part_taxed(
    events: tuple[_Event, ...], taxed: str, tax: str
) -> None:
    """The decision, the entry, the yearly state and the taxable agree."""
    result, waived = _july(*events), _july(*events, waived=True)
    decision = _decision(result)
    assert decision.reason_code == "renewal_increment_in_minimum_taxed"
    assert decision.inputs["increment"] == _D("145.00")
    assert decision.inputs["eligible_amount"] == _D(taxed)
    assert decision.amount == _D(tax)
    posted = [
        e.amount
        for e in result.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]
    assert posted == ([_D(tax)] if _D(tax) else [])
    earnings = result.closing_state.cash.earnings
    assert earnings.renewal_taxed == _D(taxed)
    assert earnings.taxable == waived.closing_state.cash.earnings.taxable - _D(taxed)


def test_the_months_to_come_stay_whole() -> None:
    """The trattamento test reads 104.64 of July and 145 for each of 13 runs.

    The state opens empty, so the year is projected on the 14 runs of 2026:
    the 12 months, the tredicesima and the quattordicesima, less July.
    """
    (credit,) = (
        d for d in _july(_SICK).decisions if d.capability == "trattamento_integrativo"
    )
    assert credit.inputs["substitute_income"] == _D("104.64") + 13 * _D(145)


def test_the_top_up_of_the_employer_keeps_its_share() -> None:
    """Metalmeccanico C3, a month of maternity: 230.97 of 2,211.43 topped up.

    53.17 x 230.97 / 2,211.43 = 5.55, taxed 0.28.
    """
    decision = _decision(
        _july(_MATERNITY, ccnl="metalmeccanico-federmeccanica", level="C3")
    )
    assert decision.inputs["increment"] == _D("53.17")
    assert decision.inputs["eligible_amount"] == _D("5.55")
    assert decision.amount == _D("0.28")


def test_the_waiver_keeps_its_decision_and_taxes_nothing() -> None:
    """The decision of a worker out of the regime is still on the payslip."""
    decision = _decision(_july(_FIVE_DAYS, waived=True))
    assert decision.reason_code != "renewal_increment_in_minimum_taxed"
    assert "eligible_amount" not in decision.inputs
    assert decision.amount == 0


def _deducted(item_id: str) -> AbsenceDeduction:
    return AbsenceDeduction(
        item_id=item_id,
        competence_period=CompetencePeriod(year=2026, month=7),
        payment_date=date(2026, 7, 28),
        quantity=_D(1),
        amount=_D("169.57"),
        absence_days=_D(0),
    )


def _taxed(
    run: PayrollRun,
    item_id: str = "x",
    *,
    taxable: str = "1500",
    ended: date | None = None,
) -> Decimal:
    """Return what a run taxes with a tenth of its 1,695.69 deducted.

    Returns:
        The increment taken out of the ordinary base.
    """
    ctx = build_context(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=run.month),
            run=run,
            payment_date=date(2026, run.month, 28),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED, ended),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            sector=EmploymentSector.PRIVATE,
            opening_state=PeriodState.zero(),
            prior_year=PriorYearTaxFacts(employment_income=_INCOME),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    assert ctx.renewal is not None
    settled = settled_renewal(ctx, ctx.renewal, (_deducted(item_id),), _D(taxable))
    assert settled.irpef_base == -settled.renewal_taxed
    return settled.renewal_taxed


def test_never_above_the_taxable_of_the_run() -> None:
    """130.50 when the taxable holds it, else the taxable, never below zero."""
    july = PayrollRun.regular(2026, 7)
    assert _taxed(july) == _D("130.50")
    assert _taxed(july, taxable="130.49") == _D("130.49")
    assert _taxed(july, taxable="0.50") == _D("0.50")
    assert _taxed(july, taxable="-20") == 0


def test_the_ratei_an_insurer_paid_belong_to_the_extra_month() -> None:
    """They take a tenth of the 14th, and of the 13th, not of July."""
    ratei = "insurer_ratei_x"
    assert _taxed(PayrollRun.fourteenth(2026, 6), ratei) == _D("130.50")
    assert _taxed(PayrollRun.thirteenth(2026, 12), ratei) == _D("130.50")
    assert _taxed(PayrollRun.regular(2026, 7), ratei) == _D("145.00")


def test_the_ferie_an_insurer_paid_belong_to_the_month_they_are_taken() -> None:
    """They take a tenth of July, nothing at the end of the employment."""
    july, ferie = PayrollRun.regular(2026, 7), "insurer_ferie_x"
    assert _taxed(july, ferie) == _D("130.50")
    assert _taxed(july, ferie, ended=date(2026, 7, 31)) == _D("145.00")


def _last_month(taken: int, *, waived: bool) -> PeriodResult:
    """Return November 2026 of an Autoscuole worker hired and gone within it.

    Returns:
        The run that withholds the ferie ``taken`` in excess, in twelfths.
    """
    waivers = frozenset({SubstituteTaxRegime.RINNOVO}) if waived else frozenset()
    hired = date(2026, 11, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 28),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, date(2026, 11, 30), recover_excess_ferie=True
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                full_time_week_days=5,
                sector=EmploymentSector.PRIVATE,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            prior_year=PriorYearTaxFacts(
                employment_income=_INCOME, waived_regimes=waivers
            ),
            opening_state=fresh_tax_year(
                2026,
                leave_balances=(
                    LeaveBalance(LeaveBucket.FERIE, 2026, _D(0), _D(taken)),
                    LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, _D(0), _D(0)),
                ),
            ),
        )
    )


@pytest.mark.parametrize(("taken", "taxed"), [(300, "140.00"), (310, "78.95")])
def test_ferie_in_excess_never_take_the_taxable_below_zero(
    taken: int, taxed: str
) -> None:
    """The run closes on the taxable its own contributions leave.

    With 310 twelfths withheld the taxable is 78.95, less than the 140.00 of
    the increment: all of it is taxed at 5% and none stays ordinary.
    """
    earnings = _last_month(taken, waived=False).closing_state.cash.earnings
    waived = _last_month(taken, waived=True).closing_state.cash.earnings
    assert earnings.renewal_taxed == _D(taxed)
    assert earnings.taxable == waived.taxable - _D(taxed)


def test_the_ratei_lost_to_an_absence_are_lost_once() -> None:
    """September and November without pay nor ratei: 10/12 of the 13th.

    145 x 10/12 = 120.83; the two months tax nothing.
    """
    gone = {
        month: PeriodFacts(
            events=(
                AbsenceEvent(
                    date(2026, month, 1),
                    _D(176),
                    end_date=date(2026, month, 30),
                    no_pay_due=True,
                    suspends_accrual=True,
                ),
            )
        )
        for month in (9, 11)
    }
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                sector=EmploymentSector.PRIVATE,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            prior_year=PriorYearTaxFacts(employment_income=_INCOME),
            periods=gone,
        )
    )
    taxed = [_decision(r).inputs["eligible_amount"] for r in year.period_results]
    whole = _D(145)
    assert taxed[-6:] == [whole, 0, whole, 0, whole, _D("120.83")]
    last = year.period_results[-1].closing_state.cash.earnings
    assert last.renewal_taxed == 4 * _D(110) + 7 * whole + _D("120.83")
