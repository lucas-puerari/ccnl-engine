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
from ccnl_engine.event.total.handlers import _EventTotals
from ccnl_engine.events import AbsenceEvent, MaternityLeaveEvent, SicknessEpisode
from ccnl_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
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


def _totals(inps: str, irpef: str) -> _EventTotals:
    zero = _D(0)
    return _EventTotals(_D(inps), zero, _D(irpef), zero, zero, zero, zero)


def _taxed(
    totals: _EventTotals,
    run: PayrollRun,
    absences: tuple[AbsenceDeduction, ...] = (),
    withheld: tuple[AbsenceDeduction, ...] = (),
) -> Decimal:
    ctx = build_context(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=run.month),
            run=run,
            payment_date=date(2026, run.month, 28),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            sector=EmploymentSector.PRIVATE,
            opening_state=PeriodState.zero(),
            prior_year=PriorYearTaxFacts(employment_income=_INCOME),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    return settled_renewal(ctx, totals, absences, withheld).renewal_taxed


def _deducted(amount: str) -> AbsenceDeduction:
    return AbsenceDeduction(
        item_id="x",
        competence_period=CompetencePeriod(year=2026, month=7),
        payment_date=date(2026, 7, 28),
        quantity=_D(1),
        amount=_D(amount),
        absence_days=_D(0),
    )


def test_never_above_the_taxable_of_the_run() -> None:
    """Pay taken back leaves 295.69, 195.69 and 95.69 taxable by IRPEF.

    The INPS of the worker is 9.7567% of 1,696 euro: 165.47.  What is left is
    130.22, 30.22 and nothing.
    """
    july = PayrollRun.regular(2026, 7)
    assert _taxed(_totals("0", "0"), july) == _D("145.00")
    assert _taxed(_totals("0", "-1400"), july) == _D("130.22")
    assert _taxed(_totals("0", "-1500"), july) == _D("30.22")
    assert _taxed(_totals("0", "-1600"), july) == 0


def test_the_taxable_bears_the_inps_on_the_minimum_base() -> None:
    """195.69 left also for INPS: 9.7567% of 1,511, 26 days of 58.13, is 147.42."""
    july = PayrollRun.regular(2026, 7)
    assert _taxed(_totals("-1500", "-1500"), july) == _D("48.27")


def test_what_an_insurer_paid_leaves_only_the_extra_month_it_belongs_to() -> None:
    """The ratei INPS paid, 169.569 of 1,695.69: a tenth of the fourteenth."""
    paid = (_deducted("169.57"),)
    none = _totals("0", "0")
    assert _taxed(none, PayrollRun.fourteenth(2026, 6), withheld=paid) == _D("130.50")
    assert _taxed(none, PayrollRun.regular(2026, 7), withheld=paid) == _D("145.00")
    assert _taxed(none, PayrollRun.regular(2026, 7), absences=paid) == _D("130.50")
