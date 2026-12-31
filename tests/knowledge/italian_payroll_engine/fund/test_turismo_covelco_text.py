"""The contributo di assistenza of the Commissione nazionale, Turismo.

Federalberghi copy of the 2010 text (sha256 efa7c43d517c), PDF pp. 191-192:

- art. 246: computed "sulle retribuzioni corrisposte ai lavoratori
  dipendenti";
- art. 247: "0,20 per cento di cui lo 0,10 per cento a carico dei lavoratori
  e lo 0,10 per cento a carico del datore di lavoro"; c. 2: the firm pays as
  much as its workers do;
- art. 249 c. 2: withheld from every worker "ad eccezione di quelli che
  manifestino la loro contraria volontà" in writing;
- art. 248: the provincial associations have the "facoltà" to add rates of
  their own: the caller states what such an agreement sets.

Artt. 284-287 (pp. 206-207) say the same of the campeggi.

Level 4 in 2026: 1695.69 a month from May, 0.10% = 1.70 each, on the
thirteenth too; in the minor hotels 1688.98, 1.69 each.  The worker's share
comes off the net pay after the tax.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import BilateralFundEvent
from italian_payroll_engine.fund.health.default.policies import ON_STATEMENT
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_HIRED = date(2025, 1, 1)
_USUAL = frozenset({"ebnt", "fast"})
_JUNE = PayrollRun.regular(2026, 6)


def _run(
    funds: frozenset[str] | None,
    run: PayrollRun = _JUNE,
    ccnl_id: str = "turismo-federalberghi",
    events: tuple[BilateralFundEvent, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month or 6, 22),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
            facts=PeriodFacts(events=events),
        )
    )


def _shares(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("covelco_")
    }


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    "run", [_JUNE, PayrollRun.thirteenth(2026, 12)], ids=["june", "thirteenth"]
)
def test_each_party_pays_a_tenth_of_a_percent(run: PayrollRun) -> None:
    """0.10% of 1695.69 each; only the worker's 1.70 is off the net pay."""
    plain, named = _run(_USUAL, run), _run(_USUAL | {"covelco"}, run)

    assert _shares(named) == {"er": Decimal("1.70"), "emp": Decimal("1.70")}
    assert plain.period_net - named.period_net == Decimal("1.70")
    assert named.period_gross == plain.period_gross


def test_the_minor_hotels_pay_it_on_their_paga_base() -> None:
    """Artt. 244-249 make no exception for them: 0.10% of 1688.98."""
    result = _run(_USUAL | {"covelco"}, ccnl_id="turismo-federalberghi-alberghi-minori")

    assert result.period_gross == Decimal("1688.98")
    assert _shares(result) == {"er": Decimal("1.69"), "emp": Decimal("1.69")}


@pytest.mark.census("turismo-federalberghi")
def test_a_worker_who_refused_leaves_out_both_shares() -> None:
    """The firm owes what its workers pay: the fund is not named."""
    result = _run(_USUAL)

    assert _shares(result) == {}
    assert ON_STATEMENT not in {i.code for i in result.issues}


@pytest.mark.census("turismo-federalberghi")
def test_unnamed_it_is_a_notice() -> None:
    """No funds stated: nothing is withheld, and a notice says why."""
    result = _run(None)

    assert _shares(result) == {}
    (notice,) = [i for i in result.issues if i.code == ON_STATEMENT]
    assert not notice.blocks
    assert notice.message == (
        "the CCNL provides for covelco and the measure or the payment depends "
        "on facts the run does not hold (a provincial agreement, the refusal "
        "of the worker): nothing is posted; name it in "
        "EmployerProfile.contractual_funds if the employer pays it"
    )


@pytest.mark.census("turismo-federalberghi")
def test_a_local_levy_is_what_the_caller_states() -> None:
    """Art. 248: 0.85 each, 0.05% of 1695.69, beside the national 1.70."""
    funds = _USUAL | {"covelco"}
    local = BilateralFundEvent(date(2026, 6, 30), Decimal("0.85"), Decimal("0.85"))
    national, both = _run(funds), _run(funds, events=(local,))

    assert _shares(both) == _shares(national)
    assert national.period_net - both.period_net == Decimal("0.85")
    assert both.period_gross == national.period_gross
