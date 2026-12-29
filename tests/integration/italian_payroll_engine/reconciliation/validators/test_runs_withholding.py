"""Withholding invariants of period runs.

The annual IRPEF reconciles and a large bonus is withheld on the payslip
that pays it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import ULTERIORE_RECOVERY
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import BonusEvent
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.ceiling.validators import (
    check_irpef_annual_reconciliation,
    net_annual_irpef,
)
from italian_payroll_engine.reconciliation.types import RunFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.knowledge.italian_payroll_engine.irpef.oracles import (
    net_irpef as oracle_net_irpef,
)
from tests.knowledge.italian_payroll_engine.withholding.oracles import (
    extra_month_withholding,
    regular_month_withholding,
)
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.year.results import CompetenceYearResult

_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"
_YEAR = 2026
_OPENING = PeriodState.zero()
_CEILING = Decimal(122_295)


def _run(
    month: int = 1,
    opening: PeriodState = _OPENING,
    **kwargs: object,
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=_YEAR, month=month),
            payment_date=date(_YEAR, month, 27),
            ccnl_id=_CCNL,
            level_code=_LEVEL,
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=opening,
            **kwargs,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _with_ytd(result: PeriodResult, **ytd: object) -> PeriodResult:
    state = result.closing_state
    closing = replace(state, cash=replace(state.cash, **ytd))  # type: ignore[arg-type]
    return replace(result, closing_state=closing)


@cache
def _last_two() -> tuple[PeriodResult, PeriodResult]:
    results = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    ).period_results
    return results[-2], results[-1]


class TestIrpefAnnualReconciliation:
    """The run closing the last withholding slot settles the IRPEF of the year."""

    def test_real_year_passes(self) -> None:
        """The conguaglio of a real year settles the net annual IRPEF."""
        previous, last = _last_two()
        assert last.closing_state.cash.is_complete
        assert (
            check_irpef_annual_reconciliation(last, previous.closing_state, RunFacts())
            == []
        )

    def test_withheld_off_by_more_than_a_cent_is_reported(self) -> None:
        """IRPEF withheld one euro above the annual IRPEF is a violation."""
        previous, last = _last_two()
        tax = last.closing_state.cash.tax
        bad = _with_ytd(last, tax=replace(tax, irpef=tax.irpef + 1))

        (violation,) = check_irpef_annual_reconciliation(
            bad, previous.closing_state, RunFacts()
        )
        assert violation.invariant_id == "irpef_annual_reconciliation"
        assert violation.actual == violation.expected + 1  # type: ignore[operator]

    def test_shortfall_left_counts_as_due(self) -> None:
        """IRPEF the pay did not cover still settles the year with it."""
        previous, last = _last_two()
        tax = last.closing_state.cash.tax
        short = _with_ytd(
            last,
            tax=replace(tax, irpef=tax.irpef - 30),
            shortfall=WithholdingShortfall(irpef=Decimal(30)),
        )
        assert (
            check_irpef_annual_reconciliation(short, previous.closing_state, RunFacts())
            == []
        )

    def test_one_cent_is_within_rounding(self) -> None:
        """A one-cent difference is rounding, not a violation."""
        previous, last = _last_two()
        tax = last.closing_state.cash.tax
        bad = _with_ytd(last, tax=replace(tax, irpef=tax.irpef + Decimal("0.01")))
        assert (
            check_irpef_annual_reconciliation(bad, previous.closing_state, RunFacts())
            == []
        )

    def test_earlier_slot_is_not_checked(self) -> None:
        """A run before the last slot is not reconciled."""
        result = _run()
        tax = result.closing_state.cash.tax
        bad = _with_ytd(result, tax=replace(tax, irpef=tax.irpef + 1))
        assert check_irpef_annual_reconciliation(bad, _OPENING, RunFacts()) == []

    def test_projected_taxable_off_final_is_reported(self) -> None:
        """IRPEF settled on a taxable other than the final one is a violation."""
        previous, last = _last_two()
        final = last.closing_state.cash.earnings.taxable
        facts = RunFacts(projected_taxable=final + Decimal("22.11"))

        (violation,) = check_irpef_annual_reconciliation(
            last, previous.closing_state, facts
        )
        assert violation.invariant_id == "irpef_annual_reconciliation"
        assert violation.expected == final
        assert violation.actual == final + Decimal("22.11")

    def test_two_cents_of_taxable_are_rounding(self) -> None:
        """A two-cent taxable difference is rounding, not a violation."""
        previous, last = _last_two()
        final = last.closing_state.cash.earnings.taxable
        facts = RunFacts(projected_taxable=final - Decimal("0.02"))
        assert (
            check_irpef_annual_reconciliation(last, previous.closing_state, facts) == []
        )

    def test_high_earner_settles_on_final_taxable(self) -> None:
        """Above the 1% addizionale threshold the last slot uses actual INPS.

        Bancari QD4 earns about 67,000 EUR, above the 56,224 EUR threshold
        of the 1% addizionale INPS (INPS circ. 6/2026 par. 5).  The last run must
        project its taxable income with the INPS it actually withholds, so
        the conguaglio settles the IRPEF of the final taxable income.
        """
        results = calculate_competence_year(
            year_plan(_YEAR, "bancari-abi", "QD4"),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        ).period_results
        last = results[-1]
        assert last.closing_state.cash.tax.irpef == net_annual_irpef(
            last.tax_computation
        )

    def test_net_annual_irpef_uses_deductions_only(self) -> None:
        """Credits paid on the payslip do not lower the IRPEF due."""
        computation = TaxComputation(
            ordinary_tax=Decimal(0),
            trattamento_integrativo=Decimal(0),
            withholding_due=Decimal(0),
            components=(
                TaxLineItem("irpef_gross", Decimal(1_000), "art11-tuir", "Art. 11"),
                TaxLineItem("work_deduction", Decimal(300), "art13-tuir", "Art. 13"),
                TaxLineItem(
                    "trattamento_integrativo", Decimal(1_200), "dl3", "D.L. 3/2020"
                ),
            ),
        )
        assert net_annual_irpef(computation) == Decimal(700)

    def test_net_annual_irpef_is_floored_at_zero(self) -> None:
        """Deductions above the gross IRPEF give no IRPEF due."""
        computation = TaxComputation(
            ordinary_tax=Decimal(0),
            trattamento_integrativo=Decimal(0),
            withholding_due=Decimal(0),
            components=(
                TaxLineItem("irpef_gross", Decimal(100), "art11-tuir", "Art. 11"),
                TaxLineItem("work_deduction", Decimal(300), "art13-tuir", "Art. 13"),
            ),
        )
        assert net_annual_irpef(computation) == Decimal(0)


def _november_irpef(result: CompetenceYearResult) -> Decimal:
    (november,) = (
        r
        for r in result.period_results
        if r.period_id.month == 11
        and r.run is not None
        and r.run.run_kind is RunKind.REGULAR
    )
    return november.tax_computation.ordinary_tax


def _final_taxable(result: CompetenceYearResult) -> Decimal:
    return result.period_results[-1].closing_state.cash.earnings.taxable


def test_large_bonus_leaves_every_net_non_negative() -> None:
    """A 20,000 EUR bonus in November must not make a later net negative.

    The IRPEF of the bonus used to be withheld over the remaining slots of
    the year instead of on the bonus payslip, so the tredicesima run
    withheld more than it paid and ``net_pay_non_negative`` rejected the
    year.
    """
    bonus = BonusEvent(event_date=date(_YEAR, 11, 10), amount=Decimal(20_000))
    result = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL, events={11: (bonus,)}),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert all(r.period_net >= 0 for r in result.period_results)


def test_large_bonus_is_withheld_on_the_payslip_that_pays_it() -> None:
    """A 20,000 EUR bonus in November is withheld apart on its payslip.

    Art. 23 c. 2 DPR 600/1973: lett. a) withholds on the pay of the period
    with its deductions, lett. b) on the "compensi della stessa natura" of
    the mensilità aggiuntive, among which AdE circ. 15/E/2007 par. 2.4 lists
    the annual premiums, on the brackets divided by twelve and without
    deductions.

    November pays its 2,211.43, two further quotas of 1/26 (CCNL art. 9: 1
    November and the 4 November celebrated on Sunday 1 November), 170.11,
    and the 20,000: 22,381.54, an INPS base of 22,382 (INPS circ. 208/2001);
    employee INPS 9.19% (2,056.91) + 0.30% (67.15) + the additional 1% above
    4,685.00 (INPS circ. 6/2026 par. 5: 17,697 x 1% = 176.97) = 2,301.03;
    taxable 20,080.51.  The bonus net of 9.49% INPS,
    the employee rate of the run (an engine choice: the statute does not
    split the INPS of the run, and the 1% above the band falls on the rest
    of the month), is 18,102.00, taxed under lett.
    b): 23% of 2,333.33 + 33% up to 4,166.67 + 43% of the rest = 7,133.86.
    The rest, 1,978.51, is taxed under lett. a): 23% = 455.06.  The year is
    projected at 19,852.39 (January to October, which pays 1/26 more for 4
    October, a Sunday: 85.06 less 8.07 of INPS) + 20,080.51 + December and
    tredicesima 4,422.86 less 9.49% INPS = 43,936.03: art. 13 1,910 x 0.2756
    = 526.40, times 30/365 = 43.27; no ulteriore detrazione above 40,000.
    November withholds 7,133.86 + 455.06 - 43.27 = 7,545.65.

    Without the bonus November's taxable is 2,381.54 less 9.49% of 2,382
    (226.05) = 2,155.49, taxed 495.76; the year is projected at 19,852.39 +
    2,155.49 + 4,003.13 = 26,011.01: art. 13 1,910 + 1,190 x 0.1529 + 65 =
    2,156.95, times 30/365 = 177.28; ulteriore detrazione 1,000 x 30/365 =
    82.19; November withholds 236.29.

    The ulteriore detrazione the months before the bonus recognized is not
    due on the final income: L. 207/2024 art. 1 c. 7 recovers it in ten
    installments, nine of them after the conguaglio, so the IRPEF withheld
    plus those nine is the net IRPEF of the final taxable.
    """
    bonus = BonusEvent(event_date=date(_YEAR, 11, 10), amount=Decimal(20_000))
    with_bonus = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL, events={11: (bonus,)}),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    without = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    separate = extra_month_withholding(Decimal("18102.00"))
    regular = regular_month_withholding(Decimal("1978.51"), Decimal("43936.03"), 30)
    assert separate == Decimal("7133.86")
    assert _november_irpef(with_bonus) == separate + regular == Decimal("7545.65")
    assert _november_irpef(without) == regular_month_withholding(
        Decimal("2155.49"), Decimal("26011.01"), 30
    )
    assert _november_irpef(without) == Decimal("236.29")
    final = with_bonus.period_results[-1].closing_state.cash
    withheld = sum(
        (r.tax_computation.ordinary_tax for r in with_bonus.period_results),
        Decimal(0),
    )
    plan = final.obligations.recovery_of(_YEAR, ULTERIORE_RECOVERY)
    assert plan is not None
    expected = oracle_net_irpef(final.earnings.taxable)
    assert abs(withheld + plan.residual - expected) <= Decimal("0.01")
