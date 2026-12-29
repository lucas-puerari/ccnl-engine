"""The ratei an insurer paid, from the run of the illness to the extra month.

Autoscuole level 4, hired on 1 May 2026, 1509.81 a month.  Sick for the whole
of June: INPS pays 890.47, a fourteenth of it 63.61 for each extra month
(art. 23 D c. 5).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.extra_month.insurer.services import (
    RATEI_UNKNOWN,
    _clause,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.base.normal.types import CountedIndemnity
from tests.knowledge.italian_payroll_engine.builders_autoscuole import autoscuole_run

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.results import PeriodResult

_PART = Decimal("63.61")
_BASE = InpsSicknessBase(Decimal("1509.81"), Decimal(0))


def _sick(month: int, last: int) -> SicknessEpisode:
    return SicknessEpisode(
        f"S{month}", date(2026, month, 1), date(2026, month, last), inps_base=_BASE
    )


def _june() -> PeriodState:
    may = autoscuole_run(PayrollRun.regular(2026, 5), PeriodState.zero())
    return autoscuole_run(
        PayrollRun.regular(2026, 6), may.closing_state, _sick(6, 30)
    ).closing_state


def _fourteenth(state: PeriodState) -> PeriodResult:
    return autoscuole_run(PayrollRun.fourteenth(2026, 6), state)


def _withheld(result: PeriodResult) -> Decimal:
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id == f"insurer_ratei_{result.run and result.run.run_id}"
        ),
        Decimal(0),
    )


def _kept(state: PeriodState) -> dict[tuple[str, int], Decimal | None]:
    return {
        (w.kind.value, w.payment_year): w.insurer_ratei
        for w in state.accrual.extra_month_windows
    }


def _unknown(state: PeriodState) -> PeriodState:
    windows = tuple(
        replace(w, insurer_ratei=None) for w in state.accrual.extra_month_windows
    )
    return replace(state, accrual=replace(state.accrual, extra_month_windows=windows))


def test_the_part_leaves_the_bases_but_that_of_the_tfr() -> None:
    """251.64 less 63.61: contributions on 188 euro, the TFR on 251.64.

    188 x 9.4567% = 17.78.  TFR: 251.64 / 13.5 less 0.50% of 188 = 17.70.
    """
    result = _fourteenth(_june())
    items = {i.item_id: i for i in result.pay_items}
    run_id = "2026-06-fourteenth"
    item = items[f"insurer_ratei_{run_id}"]
    assert (item.amount, item.quantity) == (_PART, Decimal(1))
    assert item.kind == "absence_deduction"
    assert item.source is not None
    assert "ratei" in item.source
    assert items[f"inps_employee_{run_id}"].amount == Decimal("17.78")
    tfr = [i.amount for i in result.pay_items if i.kind == "tfr_accrual_item"]
    assert sum(tfr) == Decimal("17.70")
    entry = next(e for e in result.ledger_entries if e.source_item_id == item.item_id)
    assert (entry.account, entry.amount) == (AccountKind.EMPLOYEE_DEDUCTIONS, _PART)
    decision = next(
        d for d in result.decisions if d.reason_code == "insurer_ratei_withheld"
    )
    assert (decision.capability, decision.amount) == ("sickness", -_PART)
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == (
        "ccnl/autoscuole-unasca:work_rules.sickness_rules.counted_indemnity"
    )
    assert decision.rule_version == "2026"


def test_two_illnesses_add_up_and_another_month_adds_nothing() -> None:
    """June and July in the 13th, July alone in the 14th of 2027.

    July: 28 days, 17 at half and 11 at 66.66%, 929.61, a fourteenth 66.40.
    """
    paid = _fourteenth(_june()).closing_state
    july = autoscuole_run(PayrollRun.regular(2026, 7), paid, _sick(7, 31))
    assert _kept(july.closing_state) == {
        ("thirteenth", 2026): _PART + Decimal("66.40"),
        ("fourteenth", 2027): Decimal("66.40"),
    }
    august = autoscuole_run(PayrollRun.regular(2026, 8), july.closing_state)
    assert _kept(august.closing_state) == _kept(july.closing_state)
    assert _withheld(august) == 0


def test_the_end_of_the_employment_closes_both_extra_months() -> None:
    """Sick in July, out on the 31st: 63.61 of June and twice the 66.40 of July."""
    paid = _fourteenth(_june()).closing_state
    july = autoscuole_run(
        PayrollRun.regular(2026, 7), paid, _sick(7, 31), ended=date(2026, 7, 31)
    )
    assert _withheld(july) == _PART + 2 * Decimal("66.40")


def test_an_extra_month_without_ratei_withholds_nothing() -> None:
    """Hired on 20 July and out on the 31st: 12 days accrue no month."""
    result = autoscuole_run(
        PayrollRun.regular(2026, 7),
        PeriodState.zero(),
        hired=date(2026, 7, 20),
        ended=date(2026, 7, 31),
    )
    assert _withheld(result) == 0
    assert RATEI_UNKNOWN not in {i.code for i in result.issues}


def test_an_illness_of_june_after_the_fourteenth() -> None:
    """June withholds its part of the 14th already paid and keeps the other."""
    may = autoscuole_run(PayrollRun.regular(2026, 5), PeriodState.zero())
    paid = _fourteenth(may.closing_state)
    assert _withheld(paid) == 0
    june = autoscuole_run(PayrollRun.regular(2026, 6), paid.closing_state, _sick(6, 30))
    assert _withheld(june) == _PART
    assert _kept(june.closing_state) == {("thirteenth", 2026): _PART}


def test_an_extra_month_of_the_month_of_the_hire_has_nothing_before() -> None:
    """Hired in June: the window of the 14th opens there, with no run before."""
    result = autoscuole_run(
        PayrollRun.fourteenth(2026, 6), PeriodState.zero(), hired=date(2026, 6, 1)
    )
    assert RATEI_UNKNOWN not in {i.code for i in result.issues}


def test_an_unknown_part_stays_unknown() -> None:
    """A state of an earlier schema: an illness added later does not complete it."""
    state = _unknown(_june())
    july = autoscuole_run(PayrollRun.regular(2026, 7), state, _sick(7, 31))
    assert _kept(july.closing_state)["thirteenth", 2026] is None
    result = _fourteenth(state)
    assert _withheld(result) == 0
    notice = next(i for i in result.issues if i.code == RATEI_UNKNOWN)
    assert (notice.status, notice.fact, notice.capability, notice.blocks) == (
        CalculationStatus.PROVISIONAL,
        "insurer_ratei",
        "sickness",
        False,
    )
    assert "ImportedRatei.insurer_ratei" in notice.message
    assert "without a sickness, an injury or a maternity leave" in notice.message


def test_the_end_withholds_the_part_known_and_names_the_other() -> None:
    """The 14th of 2027 opened in July: known; the 13th is not."""
    paid = _unknown(_fourteenth(_june()).closing_state)
    july = autoscuole_run(
        PayrollRun.regular(2026, 7), paid, _sick(7, 31), ended=date(2026, 7, 31)
    )
    assert _withheld(july) == Decimal("66.40")
    assert RATEI_UNKNOWN in {i.code for i in july.issues}


def test_the_clause_of_either_insurer() -> None:
    """The sickness clause, the injury one, the maternity one, or none of them."""
    ccnl = load_ccnl("autoscuole-unasca")
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    whole = work.sickness_rules.model_copy(
        update={"counted_indemnity": CountedIndemnity.WHOLE}
    )
    kept = work.insured_absence.model_copy(
        update={"injury": injury.model_copy(update={"extra_months_withheld": False})}
    )

    def of(**changes: object) -> CCNL:
        rules = work.model_copy(update=changes)
        return ccnl.model_copy(update={"work_rules": rules})

    sick = "work_rules.sickness_rules.counted_indemnity"
    hurt = "work_rules.insured_absence.injury.extra_months_withheld"
    assert _clause(of(insured_absence=None)) == sick
    assert _clause(of(insured_absence=kept)) == sick
    assert _clause(of(sickness_rules=None)) == hurt
    assert _clause(of(sickness_rules=whole)) == hurt
    assert _clause(of(sickness_rules=whole, insured_absence=kept)) is None
    assert _clause(of(sickness_rules=None, insured_absence=None)) is None
    none = work.insured_absence.model_copy(update={"injury": None})
    assert _clause(of(sickness_rules=whole, insured_absence=none)) is None
    assert _clause(ccnl.model_copy(update={"work_rules": None})) is None
    maternity = work.insured_absence.maternity
    assert maternity is not None
    leave = none.model_copy(
        update={
            "maternity": maternity.model_copy(update={"extra_months_withheld": True})
        }
    )
    assert _clause(of(sickness_rules=whole, insured_absence=leave)) == (
        "work_rules.insured_absence.maternity.extra_months_withheld"
    )
