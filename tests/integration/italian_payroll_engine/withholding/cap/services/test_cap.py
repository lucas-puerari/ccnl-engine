"""IRPEF and surtax withheld up to the pay left, the shortfall carried.

Art. 23 c. 3 DPR 600/1973 (art. 33 c. 4 D.Lgs. 33/2025 from 2027): the
conguaglio settles the tax on the whole year; what the pay cannot cover on
the last slot is communicated to the worker.

The Metalmeccanico C3 case: 100 absence hours at 12.50 EUR deduct 1,250 EUR
of the 2,158.26 EUR January pay, and a 3,000 EUR fringe benefit in kind,
above the 1,000 EUR threshold, is taxed in full.  The expectation is derived
by hand:

- INPS base 2,158.26 - 1,250 + 3,000 = 3,908.26, 3,908 to the whole euro
  (INPS circ. 208/2001); employee INPS 9.19% IVS (359.15) plus 0.30% CIGS
  (11.72), rounded per component: 370.87; pay left in cash 2,158.26 -
  1,250 - 370.87 = 537.39;
- taxable of the month 3,908.26 - 370.87 = 3,537.39, taxed on the brackets
  divided by twelve (art. 23 c. 2 lett. a) DPR 600/1973): 23% of 2,333.33
  plus 33% of the rest = 934.01;
- projected taxable: 3,537.39 plus twelve slots of 2,158.26 less 9.49% INPS
  (2,457.83 on 25,899.12): 26,978.68; art. 13 deduction 1,910 + 1,190 *
  0.0785 + 65 = 2,068.42, times 31/365 = 175.67; ulteriore detrazione
  1,000 * 31/365 = 84.93; IRPEF of January 934.01 - 175.67 - 84.93 = 673.41
  (``regular_month_withholding``);
- shortfall: 673.41 - 537.39 = 136.02, carried to February.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from functools import cache
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import AbsenceEvent, FringeEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.integration.italian_payroll_engine.period.builders import (
    period_request,
)
from tests.knowledge.italian_payroll_engine.irpef.oracles import net_irpef
from tests.knowledge.italian_payroll_engine.withholding.oracles import (
    regular_month_withholding,
)
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.year.results import CompetenceYearResult

_CCNL = "metalmeccanico-federmeccanica"
_YEAR = 2026
_ZERO = Decimal(0)
_PAY = Decimal("2158.26")
_ABSENCE = AbsenceEvent(
    event_date=date(_YEAR, 1, 15), hours=Decimal(100), hourly_rate=Decimal("12.50")
)
_FRINGE = FringeEvent(event_date=date(_YEAR, 1, 20), amount=Decimal(3000))


def _run(
    month: int, opening: PeriodState, *events: AbsenceEvent | FringeEvent
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=_YEAR, month=month),
            payment_date=date(_YEAR, month, 27),
            ccnl_id=_CCNL,
            level_code="C3",
            opening_state=opening,
            events=events,
            prior_year=RENEWAL_WAIVED,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


@cache
def _january() -> PeriodResult:
    return _run(1, PeriodState.zero(), _ABSENCE, _FRINGE)


@cache
def _year() -> CompetenceYearResult:
    return calculate_competence_year(
        year_plan(_YEAR, _CCNL, "C3", events={1: (_ABSENCE, _FRINGE)}),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _expected_january_irpef() -> Decimal:
    upcoming = 12 * _PAY
    inps = (upcoming * Decimal("0.0949")).quantize(Decimal("0.01"), ROUND_HALF_UP)
    projected = Decimal("3537.39") + upcoming - inps
    return regular_month_withholding(Decimal("3537.39"), projected, 31)


def _ordinary_tax(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == AccountKind.ORDINARY_TAX
        ),
        _ZERO,
    )


class TestAbsenceShortfall:
    """The C3 January absence withholds the pay left and carries the rest."""

    def test_january_net_is_zero(self) -> None:
        """IRPEF takes the 537.39 EUR left and no more."""
        result = _january()
        assert result.period_net == Decimal("0.00")
        assert _ordinary_tax(result) == Decimal("537.39")

    def test_shortfall_is_carried(self) -> None:
        """The 136.02 EUR not withheld is carried in the tax year state."""
        assert _expected_january_irpef() == Decimal("673.41")
        shortfall = _january().closing_state.cash.shortfall
        assert shortfall.irpef == _expected_january_irpef() - Decimal("537.39")
        assert shortfall.irpef == Decimal("136.02")
        assert shortfall.surtax == _ZERO

    def test_decision_records_the_cap(self) -> None:
        """The run records why it withheld less than due."""
        (decision,) = (
            d for d in _january().decisions if d.capability == "withholding_shortfall"
        )
        assert decision.reason_code == "withholding_capped"
        assert decision.amount == Decimal("136.02")
        assert decision.inputs["pay_available"] == Decimal("537.39")

    def test_catalog_capabilities_have_no_gap(self) -> None:
        """The capabilities the catalog now declares are traced every run.

        The renewal regime on the minimo is ruled out by the written waiver
        of the run.
        """
        gaps = {g.feature for g in _january().capability_report.gaps}
        declared = {
            "withholding_shortfall",
            "somma_esente",
            "rinnovo_substitute_tax",
            "notte_festivi_turni_substitute_tax",
        }
        assert gaps.isdisjoint(declared)

    def test_february_withholds_the_carried_amount(self) -> None:
        """February withholds the 136.02 EUR in full on top of its own tax.

        The IRPEF of February is the tax of its pay period, the same with or
        without the carried amount, so February withholds exactly 136.02
        EUR more than a state that carried nothing.
        """
        opening = _january().closing_state
        february = _run(2, opening)
        plain_ytd = replace(opening.cash, shortfall=WithholdingShortfall())
        plain = _run(2, replace(opening, cash=plain_ytd))
        difference = _ordinary_tax(february) - _ordinary_tax(plain)
        assert difference == Decimal("136.02")
        assert february.closing_state.cash.shortfall.total == _ZERO
        (decision,) = (
            d for d in february.decisions if d.capability == "withholding_shortfall"
        )
        assert decision.reason_code == "shortfall_withheld"
        assert decision.amount == _ZERO

    def test_year_withholds_the_oracle_irpef(self) -> None:
        """Over the year the IRPEF withheld is the net IRPEF of the oracle."""
        year = _year()
        final = year.period_results[-1].closing_state.cash
        withheld = sum((_ordinary_tax(r) for r in year.period_results), _ZERO)
        assert withheld == final.tax.irpef
        assert abs(withheld - net_irpef(final.earnings.taxable)) <= Decimal("0.01")
        assert final.shortfall.total == _ZERO
        assert all(r.period_net >= _ZERO for r in year.period_results)
        assert not [i for i in year.issues if i.code.startswith("withholding")]


def test_absence_leaving_less_than_withholdings_caps_the_irpef() -> None:
    """An absence that leaves less pay than the withholdings nets to zero.

    100 hours at 12.50 EUR deduct 1,250 EUR of 2,158.26 EUR of pay and a
    3,000 EUR fringe benefit in kind is taxed: the IRPEF of January (673.40
    EUR) exceeds the 537.39 EUR left in cash after INPS.  The IRPEF is
    withheld up to the pay left and the 136.02 EUR are carried to the next
    run (art. 23 c. 3 DPR 600/1973); the derivation is in the module
    docstring.
    """
    result = calculate_period(
        period_request(events=(_ABSENCE, _FRINGE)),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert result.period_net == Decimal("0.00")
    assert result.closing_state.cash.shortfall.irpef == Decimal("136.02")
