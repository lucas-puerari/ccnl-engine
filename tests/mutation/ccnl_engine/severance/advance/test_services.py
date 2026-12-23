"""An advance on the TFR: what it pays, what it takes off and what it refuses.

Lavoro domestico convivente, level BS in 2026, hired on 1 January 2025, a
fund of 1000 at 31 December 2025: a month accrues 1253.19 / 13.5 = 92.83
(art. 41 c. 1) and the worker may ask once a year for 70% of the TFR accrued
(art. 41 c. 2).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.decision.models import CalculationStatus, IssueCause
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.period.inputs import EmploymentPeriod, TerminationCause
from ccnl_engine.errors import InvalidInputError, OutOfScopeError
from ccnl_engine.events import TerminationTFREvent, TfrAdvanceEvent
from ccnl_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    TfrAdvancePaid,
    TfrFundBalance,
    TfrQuotaYtd,
    WeeklyHours,
)
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.period.context.request.services import build_context
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from ccnl_engine.run.models import PayrollRun, PayrollRunId, RunKind
from ccnl_engine.run.types import PeriodId
from ccnl_engine.severance.advance.services import ADVANCE_PAID, pay_tfr
from ccnl_engine.severance.revaluation.rules import YEAR_END, revalue
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.mutation.ccnl_engine.severance.revaluation.test_services import (
    _with_december,
)

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision, CalculationIssue
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.results import PeriodResult

_CCNL = "lavoro-domestico-convivente"
_OPEN = EmploymentPeriod(date(2025, 1, 1))
_FUND = TfrFundBalance(2025, Decimal(1000))
_QUOTA = Decimal("92.83")


def _event(month: int, amount: str) -> TfrAdvanceEvent:
    return TfrAdvanceEvent(date(2026, month, 20), Decimal(amount))


def _request(month: int, *events: Any, **kwargs: Any) -> PeriodCalculationRequest:  # noqa: ANN401
    kwargs.setdefault("ccnl_id", _CCNL)
    kwargs.setdefault("level_code", "BS")
    kwargs.setdefault("employment_period", _OPEN)
    kwargs.setdefault("tfr_fund", _FUND)
    kwargs.setdefault("weekly_hours", WeeklyHours(Decimal(54)))
    kwargs.setdefault("contributable_hours", ContributableHours(Decimal(234)))
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        employer=EmployerProfile(headcount=Headcount(1)),
        seniority=new_hire(2025),
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=month, year=2026),
        events=events,
        **kwargs,
    )


def _run(
    month: int,
    *events: Any,  # noqa: ANN401
    repo: Any = None,  # noqa: ANN401
    **kwargs: Any,  # noqa: ANN401
) -> PeriodResult:
    return calculate_period(
        _request(month, *events, **kwargs),
        repo=repo or bundled_repository(),
        resolver=bundled_policies(),
    )


def _advances(result: PeriodResult) -> list[CalculationDecision]:
    return [d for d in result.decisions if "advance" in d.inputs]


def _issues(result: PeriodResult) -> list[CalculationIssue]:
    return [i for i in result.issues if i.code.startswith("tfr_advance")]


def _closed(quotas: TfrQuotaYtd | None, months: range) -> PeriodState:
    """Return a state with the regular ``months`` of 2026 closed.

    Returns:
        The state, with ``quotas`` or with quotas unknown before 2027.
    """
    zero = PeriodState.zero()
    accrual = replace(
        zero.accrual,
        competence_runs=tuple(PayrollRunId(2026, m, RunKind.REGULAR) for m in months),
        tfr_quotas=() if quotas is None else (quotas,),
        tfr_quotas_known_from=2027 if quotas is None else None,
    )
    return replace(zero, accrual=accrual)


def test_the_advance_is_paid_and_kept_in_the_state() -> None:
    """One item, one entry on the TFR account, one final decision."""
    result = _run(1, _event(1, "700"))
    (item,) = (i for i in result.pay_items if i.kind == "tfr_advance_item")
    (entry,) = (e for e in result.ledger_entries if e.pay_item_kind == item.kind)
    (decision,) = _advances(result)

    assert (item.amount, item.quantity) == (Decimal(700), Decimal(1))
    assert item.payment_date == entry.payment_date == date(2026, 1, 27)
    assert item.competence_period == entry.competence_period
    assert item.item_id == entry.pay_item_id == entry.source_item_id
    assert item.item_id.endswith("_evt0")
    assert entry.entry_id == f"tfr_advance_{item.item_id}"
    assert (entry.account, entry.amount) == (AccountKind.TFR_SETTLEMENT, Decimal(700))
    assert entry.policy_decision_id == "it/tfr/settlement"
    assert decision.capability == "termination_tfr"
    assert decision.status is CalculationStatus.FINAL
    assert (decision.reason_code, decision.amount) == (ADVANCE_PAID, Decimal(700))
    assert decision.rule == f"{_CCNL}:work_rules.tfr_advance"
    assert decision.rule_version == "2026"
    assert decision.source is not None
    assert decision.source.section is not None
    assert decision.source.section.startswith("Art. 41 c. 2")
    assert decision.inputs == {
        "advance": Decimal(700),
        "advances_before": Decimal(0),
        "accrued": Decimal("1092.83"),
        "max_share": Decimal("0.70"),
    }
    assert result.closing_state.accrual.tfr_quotas == (
        TfrQuotaYtd(2026, _QUOTA, (TfrAdvancePaid(date(2026, 1, 20), Decimal(700)),)),
    )
    assert result.closing_state.termination.tfr_settled_by is None
    assert _issues(result) == []


def test_the_advances_of_one_run_count_in_turn() -> None:
    """1092.83 accrued: after 700, 392.83 are left and 275 is 70% of it.

    The second is the second of the year, and 276 is above 70% too.
    """
    result = _run(1, _event(1, "700"), _event(1, "276"))
    first, second = _advances(result)
    above, again = _issues(result)

    assert first.inputs["accrued"] == Decimal("1092.83")
    assert second.inputs["accrued"] == Decimal("392.83")
    assert second.inputs["advances_before"] == Decimal(700)
    assert (above.code, again.code) == (
        "tfr_advance_above_share",
        "tfr_advance_second_of_year",
    )
    for issue in (above, again):
        assert issue.capability == "termination_tfr"
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.cause is IssueCause.CONDITION
        assert issue.blocks is False
    assert "276 is above 70% of the TFR accrued, 274.98 of 392.83" in above.message
    assert "(CCNL Art. 41 c. 2" in above.message
    assert "advances of 700 were already paid" in again.message
    assert "(CCNL Art. 41 c. 2" in again.message
    kept = result.closing_state.accrual.tfr_quotas[0]
    assert [a.amount for a in kept.advances] == [Decimal(700), Decimal(276)]


def test_the_run_before_leaves_less_to_advance() -> None:
    """February: 1000 + 2 x 92.83 - 700 = 485.66 left; a cent more is refused."""
    opening = _run(1, _event(1, "700")).closing_state
    whole = _run(2, _event(2, "485.66"), opening_state=opening)

    assert _advances(whole)[0].inputs["accrued"] == Decimal("485.66")
    with pytest.raises(InvalidInputError, match=r"accrued, 485\.66") as raised:
        _run(2, _event(2, "485.67"), opening_state=opening)
    assert raised.value.field == "TfrAdvanceEvent.amount"
    assert raised.value.feature == "termination_tfr"


@pytest.mark.parametrize(
    ("changes", "reason", "fact", "cause"),
    [
        ({"tfr_fund": None}, "required_fact_missing", "tfr_fund", None),
        (
            {"tfr_fund": TfrFundBalance(2024, Decimal(1000))},
            "required_fact_missing",
            "tfr_fund",
            None,
        ),
        (
            {"opening_state": _closed(None, range(1, 2))},
            "required_fact_missing",
            "tfr_quotas",
            None,
        ),
        (
            {"employment_period": None},
            "required_fact_missing",
            None,
            IssueCause.CONDITION,
        ),
    ],
    ids=["no_fund", "fund_of_another_year", "no_quotas", "no_period"],
)
def test_an_advance_that_cannot_be_checked_is_paid_with_a_blocker(
    changes: dict[str, Any], reason: str, fact: str | None, cause: IssueCause | None
) -> None:
    """The payment was made: the run pays it, keeps it and blocks."""
    result = _run(2, _event(2, "5000"), **changes)
    (decision,) = _advances(result)
    (issue,) = _issues(result)

    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.INCOMPLETE,
        reason,
        Decimal(5000),
    )
    assert decision.inputs == {
        "advance": Decimal(5000),
        "advances_before": Decimal(0),
    }
    assert issue.code == f"tfr_advance_{reason}"
    assert (issue.capability, issue.fact) == ("termination_tfr", fact)
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert issue.message.startswith("the advance is paid as stated, not checked")
    if cause is not None:
        assert issue.cause is cause
    assert result.closing_state.accrual.tfr_quotas[-1].advances == (
        TfrAdvancePaid(date(2026, 2, 20), Decimal(5000)),
    )


def test_an_employer_that_withholds_tax_is_refused() -> None:
    """Artt. 17 and 19 c. 4 TUIR: the separate taxation is not modelled."""
    with pytest.raises(OutOfScopeError, match="taxed separately") as raised:
        _run(
            1,
            _event(1, "700"),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contributable_hours=None,
            weekly_hours=None,
        )
    assert raised.value.reason == "tfr_advance_separate_taxation"
    assert raised.value.feature == "termination_tfr"
    assert raised.value.remediation is not None
    assert "TfrFundBalance.advances" in raised.value.remediation


def test_an_advance_after_the_december_run_is_refused() -> None:
    """The run of the thirteenth paid after it finds the fund revalued."""
    quotas = TfrQuotaYtd(2026, Decimal(1000))
    thirteenth = PayrollRun(run_kind=RunKind.THIRTEENTH, month=12, year=2026)
    event = _event(12, "700")

    def paid(closed: range) -> PeriodResult:
        request = _request(12, event, opening_state=_closed(quotas, closed))
        return calculate_period(
            replace(request, run=thirteenth),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    assert _advances(paid(range(1, 12)))[0].reason_code == ADVANCE_PAID
    with pytest.raises(InvalidInputError, match="December run of 2026") as raised:
        paid(range(1, 13))
    assert raised.value.field == "TfrAdvanceEvent.amount"
    assert raised.value.feature == "termination_tfr"


def _context(**work_rules: Any) -> RunContext:  # noqa: ANN401
    ctx = build_context(
        _request(1, _event(1, "1000"), _event(1, "10")),
        bundled_repository(),
        bundled_policies(),
    )
    rules = ctx.contract.ccnl.work_rules
    assert rules is not None
    changed = rules.model_copy(update=work_rules) if work_rules else None
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": changed})
    return replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))


@pytest.mark.parametrize("work_rules", [{}, {"tfr_advance": None}])
def test_a_ccnl_without_the_clause_bounds_nothing(work_rules: dict[str, Any]) -> None:
    """Only the TFR accrued bounds the advances: no notice and no source."""
    effect = pay_tfr(_context(**work_rules), _QUOTA, run_to_pension_fund=False)

    assert effect.issues == ()
    assert [d.source for d in effect.decisions] == [None, None]
    assert "max_share" not in effect.decisions[0].inputs


def test_a_clause_may_allow_more_than_one_a_year() -> None:
    """Without the yearly bound the second advance has no notice of its own."""
    source = bundled_repository().load_ccnl(_CCNL).work_rules
    assert source is not None
    assert source.tfr_advance is not None
    rule = source.tfr_advance.model_copy(
        update={"once_a_year": False, "max_share": Decimal(1)}
    )
    effect = pay_tfr(_context(tfr_advance=rule), _QUOTA, run_to_pension_fund=False)

    assert effect.issues == ()


@pytest.mark.parametrize(
    ("amount", "day", "revaluation", "of_advances", "left"),
    [
        ("700", date(2026, 1, 20), "15.17", "2.54", "300"),
        ("700", date(2026, 1, 15), "15.17", "2.54", "300"),
        ("700", date(2026, 1, 14), "12.63", "0.00", "300"),
        ("1000", date(2026, 1, 20), "3.63", "3.63", "0"),
        ("1200", date(2026, 1, 20), "3.63", "3.63", "0"),
    ],
)
def test_the_year_end_revalues_an_advance_up_to_its_payment(
    amount: str, day: date, revaluation: str, of_advances: str, left: str
) -> None:
    """At 31 December the 300 left for the year, the 700 for January alone.

    December at 103.7: 1.5% + 75% x (103.7 x 1.214 / 121.5 - 1) = 4.210988%,
    12.63 on 300; January, 0.363025%, 2.54 on 700 when paid from the 15th.
    An advance beyond the fund takes the quotas, which are not revalued.
    """
    paid = (TfrAdvancePaid(day, Decimal(amount)),)
    decision = _december(TfrQuotaYtd(2026, Decimal(1000), paid))

    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "revalued"
    assert decision.amount == Decimal(revaluation)
    assert decision.inputs["fund"] == Decimal(1000)
    assert decision.inputs["fund_left"] == Decimal(left)
    assert decision.inputs["advances_of_year"] == Decimal(amount)
    assert decision.inputs["revaluation_of_advances"] == Decimal(of_advances)
    assert decision.inputs["net_revaluation"] == Decimal(revaluation)


def _december(
    quotas: TfrQuotaYtd,
    *events: TfrAdvanceEvent,
    **kwargs: Any,  # noqa: ANN401
) -> CalculationDecision:
    """Return the revaluation of December 2026, its index at 103.7.

    Returns:
        The ``tfr_revaluation`` decision of the regular run.
    """
    result = _run(
        12,
        *events,
        repo=_with_december("103.7"),
        opening_state=_closed(quotas, range(1, 12)),
        **kwargs,
    )
    (decision,) = (d for d in result.decisions if d.capability == "tfr_revaluation")
    return decision


def test_an_advance_of_late_december_costs_no_revaluation() -> None:
    """Paid on the 20th it counts the twelve months: 42.11, as without it."""
    quotas = TfrQuotaYtd(2026, Decimal(1000))
    whole = _december(quotas)
    paid = _december(quotas, _event(12, "700"))

    assert whole.amount == paid.amount == Decimal("42.11")
    assert "advances_of_year" not in whole.inputs
    assert "revaluation_of_advances" not in whole.inputs
    assert paid.inputs["revaluation_of_advances"] == Decimal("29.48")


def test_an_advance_waits_for_the_index_of_its_month() -> None:
    """Paid on 10 December it counts November, not published in the bundle."""
    quotas = TfrQuotaYtd(2026, Decimal(1000))
    early = TfrAdvanceEvent(date(2026, 12, 10), Decimal(700))
    decision = _december(quotas, early)

    assert decision.reason_code == "price_index_not_published"
    assert decision.status is CalculationStatus.INCOMPLETE
    assert decision.amount is None

    # Beyond a fund already spent nothing is revalued: no index is needed.
    spent = replace(
        quotas, advances=(TfrAdvancePaid(date(2026, 1, 20), Decimal(1000)),)
    )
    assert _december(spent, early).amount == Decimal("3.63")


def test_a_month_of_falling_prices_is_not_computed() -> None:
    """No source says how a negative rate applies, to an advance either."""
    rules = _with_december("103.7").load_year_rules(2026, TaxSector.INDUSTRIA, 50)
    revaluation = rules.tfr_revaluation
    assert revaluation is not None
    index = revaluation.price_index
    falling = revaluation.model_copy(
        update={
            "price_index": index.model_copy(
                update={"monthly": (Decimal(90), *index.monthly[1:])}
            )
        }
    )
    paid = (TfrAdvancePaid(date(2026, 1, 20), Decimal(700)),)

    result = revalue(YEAR_END, Decimal(1000), falling, 2026, advances=paid)

    assert (result.reason, result.amount) == ("negative_rate", None)


def test_the_end_after_an_advance_settles_the_rest() -> None:
    """The advance of January is not a settlement: the end of March pays."""
    state = _run(1, _event(1, "700")).closing_state
    state = _run(2, opening_state=state).closing_state
    ended = date(2026, 3, 31)
    period = EmploymentPeriod(
        date(2025, 1, 1), ended, TerminationCause.DISMISSAL, False
    )
    result = _run(
        3, TerminationTFREvent(ended), opening_state=state, employment_period=period
    )
    (due,) = (d for d in result.decisions if d.reason_code == "tfr_due")

    assert due.inputs["advances_of_year"] == Decimal(700)
    assert due.inputs["quotas_before_run"] == 2 * _QUOTA
    assert due.inputs["revaluation"] == Decimal("6.85")
    run_quota = due.inputs["run_quota"]
    assert isinstance(run_quota, Decimal)
    assert due.amount == 300 + 2 * _QUOTA + run_quota + Decimal("6.85")
    assert result.closing_state.termination.tfr_settled_by is not None


def test_an_advance_counts_in_a_year_of_unknown_quotas() -> None:
    """Imported without quotas, an advance paid in September is still taken off.

    December leaves 200 of the 1000, and a second advance has its blocker.
    """
    paid = _run(9, _event(9, "700"), opening_state=_closed(None, range(1, 9)))
    result = _run(
        12,
        _event(12, "100"),
        repo=_with_december("103.7"),
        opening_state=paid.closing_state,
    )
    (revalued,) = (d for d in result.decisions if d.capability == "tfr_revaluation")

    assert _advances(result)[0].inputs["advances_before"] == Decimal(700)
    assert revalued.inputs["fund_left"] == Decimal(200)
    assert revalued.inputs["advances_of_year"] == Decimal(800)


@pytest.mark.parametrize(("over", "paid"), [("0.00", True), ("0.01", False)])
def test_advances_above_the_whole_tfr_leave_no_settlement(
    over: str, paid: bool
) -> None:
    """Paid unchecked, they may reach the whole TFR; beyond it nothing is due."""
    ended = date(2026, 1, 31)
    period = EmploymentPeriod(
        date(2025, 1, 1), ended, TerminationCause.DISMISSAL, False
    )

    def end(advances: Decimal) -> PeriodResult:
        opening = _closed(
            TfrQuotaYtd(
                2026, Decimal(0), (TfrAdvancePaid(date(2026, 1, 10), advances),)
            ),
            range(0),
        )
        return _run(
            1,
            TerminationTFREvent(ended),
            opening_state=opening,
            employment_period=period,
        )

    # The whole fund paid before the 15th: nothing to revalue, the quota is due.
    (due,) = (d for d in end(Decimal(1000)).decisions if d.reason_code == "tfr_due")
    assert due.amount is not None
    result = end(1000 + due.amount + Decimal(over))
    items = [i.amount for i in result.pay_items if i.kind == "tfr_settlement_item"]
    codes = {i.code: i for i in result.issues if i.code.startswith("tfr_settlement")}

    if paid:
        assert (items, codes) == ([Decimal(0)], {})
    else:
        assert items == []
        (issue,) = codes.values()
        assert issue.code == "tfr_settlement_advances_above_tfr"
        assert (issue.blocks, issue.cause) == (True, IssueCause.CONDITION)


def test_an_advance_is_no_pay_to_a_garnishment() -> None:
    """The fifth is measured on the pay, as it is beside a settlement."""
    order = PersonalWithholding(
        "pignoramento",
        PersonalWithholdingKind.ORDINARY,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(1000),
    )
    withheld = [
        next(d for d in r.decisions if d.capability == "personal_withholdings").amount
        for r in (
            _run(1, personal_withholdings=(order,)),
            _run(1, _event(1, "700"), personal_withholdings=(order,)),
        )
    ]
    assert withheld[0] == withheld[1]
