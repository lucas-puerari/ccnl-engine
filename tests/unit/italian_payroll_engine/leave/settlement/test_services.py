"""Indemnity of the residual leave: paid at the CCNL basis, or not at all."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import (
    LeaveRules,
)
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.run.models import RunLeave
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.settlement.models import SettlementTerms
from italian_payroll_engine.leave.settlement.services import settle_leave
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_PERMIT = PermitRules(
    bucket=LeaveBucket.EX_FESTIVITA, annual_hours=(PermitHours(hours=Decimal(32)),)
)
_RULES = LeaveRules(
    default_annual_days=Decimal(26),
    ferie_accrual=FerieAccrual(),
    permits=(_PERMIT,),
    termination=LeaveTermination(ferie_divisor=Decimal(26), permits_hourly=True),
)
_RESOLVER = load_policy_resolver()
_ZERO = Decimal(0)


def _terms(
    rules: LeaveRules | None = _RULES,
    divisor: Decimal | None = Decimal(168),
    ratio: Decimal | None = None,
) -> SettlementTerms:
    return SettlementTerms(
        leave=LeaveTerms(rules, "ccnl/x", "1"),
        monthly_pay=Decimal("1783.75"),
        hourly_divisor=divisor,
        part_time_ratio=ratio,
        competence_period=CompetencePeriod(year=2026, month=10),
        payment_date=date(2026, 10, 27),
        tag="2026-10-regular",
        resolver=_RESOLVER,
        context=PolicyContext(year=2026, as_of=date(2026, 10, 1)),
    )


def _account(*, exact: bool = True, known: bool = True) -> LeaveAccount:
    return LeaveAccount(
        (
            LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(260), Decimal(120)),
            LeaveBalance(
                LeaveBucket.EX_FESTIVITA, 2026, Decimal(320), Decimal(192), exact=exact
            ),
        ),
        known=known,
    )


@pytest.mark.parametrize(
    ("ferie_in_tfr", "permits_in_tfr", "expected"),
    [
        (None, None, Decimal("913.65")),
        (True, True, Decimal("913.65")),
        (False, None, Decimal("113.25")),
        (None, False, Decimal("800.40")),
        (False, False, Decimal(0)),
    ],
)
def test_the_ccnl_may_leave_the_leave_out_of_the_tfr(
    ferie_in_tfr: bool | None, permits_in_tfr: bool | None, expected: Decimal
) -> None:
    """Commercio art. 253: 913.65 less the 800.40 of the ferie; the permits stay.

    ANCE impiegati art. 72 leaves both out.
    """
    termination = LeaveTermination(
        ferie_divisor=Decimal(26),
        permits_hourly=True,
        ferie_in_tfr=ferie_in_tfr,
        permits_in_tfr=permits_in_tfr,
    )
    rules = _RULES.model_copy(update={"termination": termination})

    settlement = settle_leave(_account(), _terms(rules))

    assert settlement.tfr_base == expected
    assert settlement.inps_base == settlement.irpef_base == Decimal("913.65")


def _with_hours(account: LeaveAccount, *, paid: bool = True) -> CalculationDecision:
    leave = LeaveTerms(None, "ccnl/x", "1", with_hours=paid)
    return settle_leave(account, replace(_terms(), leave=leave)).decision


def test_the_leave_paid_with_the_hours_leaves_nothing() -> None:
    """Studi art. 58, FISM annex 4: no balance, nothing due and no question."""
    decision = _with_hours(LeaveAccount((), known=True))

    assert (
        decision.status,
        decision.reason_code,
        decision.amount,
        decision.inputs,
    ) == (
        CalculationStatus.FINAL,
        "leave_paid_with_hours",
        Decimal(0),
        {},
    )


def test_a_balance_beside_the_hours_is_still_asked_about() -> None:
    """Days left from a time paid by the month are not taken as paid."""
    assert _with_hours(_account()).reason_code == "leave_accrual_not_modelled"
    empty = _with_hours(LeaveAccount((), known=True), paid=False)
    assert empty.reason_code == "leave_accrual_not_modelled"


@pytest.mark.census("commercio-confcommercio")
def test_commercio_leaves_the_ferie_out_of_the_tfr() -> None:
    """The bundled Commercio rule of art. 253, on the ferie and no permit."""
    work = load_ccnl("commercio-confcommercio").work_rules
    rules = None if work is None else work.leave_rules

    assert rules is not None
    ferie = LeaveBucket.FERIE
    assert rules.settlement_in_tfr(ferie, policy=True) is False
    assert rules.settlement_in_tfr(LeaveBucket.ROL, policy=True) is True
    assert _RULES.settlement_in_tfr(ferie, policy=True) is True
    bare = LeaveRules(default_annual_days=Decimal(26))
    assert bare.settlement_in_tfr(ferie, policy=False) is False


def test_residual_is_paid_and_settled() -> None:
    """140/12 days at 1,783.75 / 26 and 128/12 hours at 1,783.75 / 168."""
    settlement = settle_leave(_account(), _terms())

    assert [i.amount for i in settlement.items] == [
        Decimal("800.40"),
        Decimal("113.25"),
    ]
    assert settlement.decision.status is CalculationStatus.FINAL
    assert settlement.decision.amount == Decimal("913.65")
    assert settlement.inps_base == settlement.tfr_base == settlement.irpef_base
    assert settlement.inps_base == Decimal("913.65")
    assert settlement.account.unsettled() == ()
    assert settlement.decision.capability == "termination_residual_leave"
    assert settlement.decision.rule == "ccnl/x:work_rules.leave_rules.termination"
    assert all("at termination" in str(i.source) for i in settlement.items)
    assert settlement.decision.inputs == {
        "ferie_residual": Decimal(140) / 12,
        "ex_festivita_residual": Decimal(128) / 12,
        "ferie_divisor": Decimal(26),
        "ex_festivita_divisor": Decimal(168),
        "monthly_pay": Decimal("1783.75"),
    }
    assert [(i.quantity, i.source) for i in settlement.items] == [
        (Decimal(140) / 12, "residual ferie at termination, days"),
        (Decimal(128) / 12, "residual ex_festivita at termination, hours"),
    ]
    assert [e.policy_decision_id for e in settlement.entries] == [
        "it/leave/settlement"
    ] * 2


def test_part_time_permits_are_paid_at_the_full_time_hourly_quota() -> None:
    """A half-time worker's hour is worth the full-time pay over 168."""
    settlement = settle_leave(_account(), _terms(ratio=Decimal("0.5")))

    assert settlement.items[1].amount == Decimal("226.51")


_DAILY = _RULES.model_copy(
    update={
        "permits": (_PERMIT.model_copy(update={"day_hours": Decimal(8)}),),
        "termination": LeaveTermination(
            ferie_divisor=Decimal(26), permits_hourly=False
        ),
    }
)


@pytest.mark.parametrize(
    ("ratio", "amount"), [(None, Decimal("91.47")), (Decimal("0.5"), Decimal("182.95"))]
)
def test_permits_paid_by_the_day_need_no_hourly_divisor(
    ratio: Decimal | None, amount: Decimal
) -> None:
    """128/12 hours are 1.3333 days of 8 hours at the full-time pay over 26.

    Full time: 10.6667 x 1,783.75 / (26 x 8) = 91.47; half time: the hours
    were accrued at half, the day is the full-time one, 1,783.75 / 0.5.
    """
    settlement = settle_leave(
        _account(), _terms(rules=_DAILY, divisor=None, ratio=ratio)
    )

    assert settlement.decision.reason_code == "residual_leave_paid"
    assert settlement.items[1].amount == amount


def test_inexact_balance_gives_a_provisional_payment() -> None:
    """A balance resting on an estimate is paid, provisionally."""
    decision = settle_leave(_account(exact=False), _terms()).decision

    assert (decision.status, decision.reason_code) == (
        CalculationStatus.PROVISIONAL,
        "residual_leave_estimated",
    )


def test_nothing_left_is_a_final_zero() -> None:
    """A settled account pays nothing, finally."""
    settlement = settle_leave(_account().settled(), _terms())

    assert settlement.items == ()
    assert (settlement.decision.reason_code, settlement.decision.amount) == (
        "no_residual_leave",
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("account", "terms", "reason"),
    [
        (_account(), _terms(rules=None), "leave_accrual_not_modelled"),
        (_account(known=False), _terms(), "leave_history_unknown"),
        (
            _account(),
            _terms(rules=_RULES.model_copy(update={"termination": None})),
            "termination_basis_not_sourced",
        ),
    ],
)
def test_residual_without_a_basis_is_not_paid(
    account: LeaveAccount, terms: SettlementTerms, reason: str
) -> None:
    """No accrual, no history or no basis at all: incomplete, nothing paid."""
    settlement = settle_leave(account, terms)

    assert settlement.items == ()
    assert settlement.account == account
    assert (settlement.decision.status, settlement.decision.reason_code) == (
        CalculationStatus.INCOMPLETE,
        reason,
    )
    assert bool(settlement.issues) is (reason == "leave_history_unknown")


def test_the_indemnity_enters_the_bases_of_the_run() -> None:
    """The run totals take its bases, its decision, its issues and the account."""
    settlement = settle_leave(_account(), _terms())
    unknown = settle_leave(_account(known=False), _terms())
    earlier = CalculationIssue(
        code="earlier",
        message="an earlier issue of the run",
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
    )
    one = Decimal(1)
    totals = _EventTotals(
        inps_base=one,
        tfr_base=one,
        irpef_base=one,
        fringe_value=_ZERO,
        fringe_inps=_ZERO,
        fringe_irpef=_ZERO,
        substitute_base=_ZERO,
        issues=(earlier,),
    )
    added = RunLeave(settlement.account, settlement).added_to(totals)

    assert unknown.issues
    assert (added.inps_base, added.tfr_base, added.irpef_base) == (
        one + settlement.inps_base,
        one + settlement.tfr_base,
        one + settlement.irpef_base,
    )
    assert added.decisions == (settlement.decision,)
    assert added.issues == (earlier,)
    assert RunLeave(unknown.account, unknown).added_to(totals).issues == (
        earlier,
        *unknown.issues,
    )
    assert added.leave is settlement.account


def test_the_decision_cites_the_ccnl_basis() -> None:
    """Commercio: the clause of the indemnity is the source of the decision."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    assert rules.termination is not None
    assert rules.termination.provenance is not None
    settlement = settle_leave(_account(), _terms(rules=rules))

    assert settlement.decision.source == rules.termination.provenance.location


def test_the_residuals_of_every_year_are_paid_together() -> None:
    """Ferie left of 2025 and of 2026: one item for both."""
    account = LeaveAccount((
        LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(120), Decimal(60)),
        LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(120), Decimal(60)),
    ))
    settlement = settle_leave(account, _terms())

    assert [i.quantity for i in settlement.items] == [Decimal(10)]


def test_a_permit_used_up_needs_no_hourly_basis() -> None:
    """No hourly divisor, but no permit hour left: the ferie are paid."""
    account = LeaveAccount((
        LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(260), Decimal(120)),
        LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, Decimal(320), Decimal(320)),
    ))
    settlement = settle_leave(account, _terms(divisor=None))

    assert settlement.decision.reason_code == "residual_leave_paid"


def test_a_deadline_payment_is_a_leave_decision() -> None:
    """Paid at the deadline: the leave capability, rule and source of the clause."""
    deadline = PermitDeadline(
        carry_until_month=6,
        buckets=(LeaveBucket.EX_FESTIVITA,),
        provenance=load_ccnl(
            "commercio-confcommercio"
        ).work_rules.leave_rules.permit_deadline.provenance,  # type: ignore[union-attr]
    )
    terms = replace(_terms(), deadline=deadline)
    settlement = settle_leave(_account(), terms)

    assert settlement.decision.capability == "leave"
    assert settlement.decision.rule == "ccnl/x:work_rules.leave_rules.permit_deadline"
    assert settlement.decision.source == deadline.provenance.location  # type: ignore[union-attr]
    assert all("at the deadline" in str(i.source) for i in settlement.items)


@pytest.mark.parametrize(
    "slug",
    ["ced-assoced", "fiori-recisi-ancef", "distribuzione-cooperativa-ancc"],
)
def test_the_bundled_rules_pay_the_residual_at_termination(slug: str) -> None:
    """CED artt. 170-171, Fiori pp. 22 and 27, ANCC art. 187: 1/26 and hours."""
    work_rules = load_ccnl(slug).work_rules
    assert work_rules is not None
    settlement = settle_leave(_account(), _terms(work_rules.leave_rules))

    assert [i.amount for i in settlement.items] == [
        Decimal("800.40"),
        Decimal("113.25"),
    ]


def test_the_ferie_daily_extra_adds_to_each_residual_day() -> None:
    """Assaeroporti G24: 140/12 days at (1,783.75 + 5.73 x 26) / 26 = 867.25."""
    terms = replace(_terms(), ferie_day_extra=Decimal("5.73"))
    settlement = settle_leave(_account(), terms)
    assert [i.amount for i in settlement.items] == [
        Decimal("867.25"),
        Decimal("113.25"),
    ]


_CLAUSE = _RULES.model_copy(
    update={
        "termination": LeaveTermination(
            ferie_divisor=Decimal(26),
            permits_hourly=True,
            excess_recovery=RuleProvenance(status=ProvenanceStatus.MISSING),
        )
    }
)


def _overdrawn(
    bucket: LeaveBucket = LeaveBucket.FERIE, *, exact: bool = True
) -> LeaveAccount:
    excess = LeaveBalance(bucket, 2026, _ZERO, Decimal(24), exact=exact)
    left = LeaveBalance(LeaveBucket.ROL, 2026, Decimal(12), _ZERO)
    ferie_first = bucket is LeaveBucket.FERIE
    return LeaveAccount((excess, left) if ferie_first else (left, excess))


def test_the_ferie_in_excess_are_withheld() -> None:
    """Two days at 1,783.75 / 26 = 137.21 off, one hour of 168 at 10.62 on."""
    terms = replace(_terms(_CLAUSE), recover_excess=True)
    settlement = settle_leave(_overdrawn(), terms)

    ferie, rol = settlement.items
    assert (ferie.amount, ferie.quantity) == (Decimal("-137.21"), Decimal(2))
    assert ferie.source == "excess ferie at termination, days"
    assert (rol.amount, rol.source) == (
        Decimal("10.62"),
        "residual rol at termination, hours",
    )
    assert settlement.inps_base == settlement.tfr_base == Decimal("-126.59")
    assert (settlement.decision.reason_code, settlement.decision.amount) == (
        "excess_leave_recovered",
        Decimal("-126.59"),
    )
    assert settlement.account.unsettled() == ()


def test_the_ferie_in_excess_are_waived() -> None:
    """The hour left is paid and nothing is withheld."""
    terms = replace(_terms(_CLAUSE), recover_excess=False)
    settlement = settle_leave(_overdrawn(), terms)

    assert [i.amount for i in settlement.items] == [Decimal("10.62")]
    assert settlement.decision.reason_code == "excess_leave_waived"


def test_an_inexact_excess_is_an_estimate() -> None:
    """An inexact balance is withheld provisionally."""
    terms = replace(_terms(_CLAUSE), recover_excess=True)
    decision = settle_leave(_overdrawn(exact=False), terms).decision
    assert decision.reason_code == "residual_leave_estimated"


def _clauses(*, ferie: int | None, hourly: bool) -> LeaveRules:
    divisor = None if ferie is None else Decimal(ferie)
    basis = LeaveTermination(ferie_divisor=divisor, permits_hourly=hourly)
    return _RULES.model_copy(update={"termination": basis})


_NO_PERMITS = "permit_basis_not_sourced"
_NO_FERIE = "termination_basis_not_sourced"


@pytest.mark.parametrize(
    ("rules", "divisor", "bucket", "reason", "paid"),
    [
        (_RULES, None, LeaveBucket.EX_FESTIVITA, _NO_PERMITS, "800.40"),
        (_clauses(ferie=26, hourly=False), 168, "ex_festivita", _NO_PERMITS, "800.40"),
        (_clauses(ferie=None, hourly=True), 168, "ferie", _NO_FERIE, "113.25"),
    ],
    ids=["no-divisor", "no-permits", "no-ferie"],
)
def test_a_bucket_without_a_basis_leaves_the_other_paid(
    rules: LeaveRules, divisor: int | None, bucket: str, reason: str, paid: str
) -> None:
    """800.40 of ferie or 113.25 of permits: the other bucket stays open."""
    hours = None if divisor is None else Decimal(divisor)
    settlement = settle_leave(_account(), _terms(rules, divisor=hours))

    assert [i.amount for i in settlement.items] == [Decimal(paid)]
    assert settlement.inps_base == settlement.tfr_base == Decimal(paid)
    assert settlement.decision.amount == Decimal(paid)
    assert (settlement.decision.status, settlement.decision.reason_code) == (
        CalculationStatus.INCOMPLETE,
        reason,
    )
    assert [b.bucket for b in settlement.account.unsettled()] == [bucket]
    (issue,) = settlement.issues
    assert (issue.code, issue.cause, issue.blocks) == (reason, IssueCause.RULE, True)
    left = "11.67 days" if bucket == "ferie" else "10.67 hours"
    assert issue.message == (
        f"{bucket}: {left} left, and the CCNL read gives no basis to value them: "
        "they are left out and not paid; pay them outside the engine"
    )


@pytest.mark.parametrize(
    ("rules", "bucket", "recover", "reason"),
    [
        (_CLAUSE, LeaveBucket.FERIE, None, "excess_recovery_not_stated"),
        (_CLAUSE, LeaveBucket.EX_FESTIVITA, True, "leave_taken_beyond_accrual"),
        (_RULES, LeaveBucket.FERIE, True, "leave_taken_beyond_accrual"),
    ],
    ids=["not-stated", "permits", "no-clause"],
)
def test_an_excess_that_is_not_settled(
    rules: LeaveRules, bucket: LeaveBucket, recover: bool | None, reason: str
) -> None:
    """Without the choice, the clause or for the permits: the hour left is paid."""
    account = _overdrawn(bucket)
    settlement = settle_leave(account, replace(_terms(rules), recover_excess=recover))

    assert [i.amount for i in settlement.items] == [Decimal("10.62")]
    assert [b.bucket for b in settlement.account.unsettled()] == [bucket]
    assert settlement.decision.status is CalculationStatus.INCOMPLETE
    assert settlement.decision.reason_code == reason
    (issue,) = settlement.issues
    assert (issue.fact, issue.blocks) == (
        "recover_excess_ferie" if recover is None else None,
        True,
    )


def test_the_excess_left_out_is_named() -> None:
    """The bucket, its two days and that no other bucket pays for them."""
    (issue,) = settle_leave(_overdrawn(), _terms()).issues

    assert (issue.code, issue.capability, issue.status, issue.cause) == (
        "leave_taken_beyond_accrual",
        "termination_residual_leave",
        CalculationStatus.INCOMPLETE,
        IssueCause.CONDITION,
    )
    assert issue.message == (
        "ferie: 2.00 days taken beyond the accrual, and no clause read lets the "
        "employer withhold them: they are left out, neither withheld nor set off "
        "against the leave of the other buckets; check the balance"
    )


def test_two_faulty_buckets_are_both_named() -> None:
    """Ferie overdrawn and permits without a divisor: nothing paid, two blockers."""
    account = LeaveAccount((
        LeaveBalance(LeaveBucket.FERIE, 2026, _ZERO, Decimal(12)),
        LeaveBalance(LeaveBucket.ROL, 2026, Decimal(12), _ZERO),
    ))
    settlement = settle_leave(account, _terms(divisor=None))

    assert (settlement.items, settlement.account) == ((), account)
    assert (settlement.decision.reason_code, settlement.decision.amount) == (
        "leave_taken_beyond_accrual",
        None,
    )
    assert [i.code for i in settlement.issues] == [
        "leave_taken_beyond_accrual",
        "permit_basis_not_sourced",
    ]


def test_the_missing_choice_is_named() -> None:
    """The issue says what to state and that the ferie alone are left out."""
    (issue,) = settle_leave(_overdrawn(), _terms(_CLAUSE)).issues
    assert (issue.code, issue.capability, issue.status) == (
        "missing_fact",
        "termination_residual_leave",
        CalculationStatus.INCOMPLETE,
    )
    assert issue.message == (
        "the ferie taken exceed those accrued and the CCNL lets the employer "
        "withhold the days in excess at the end of the employment: state "
        "EmploymentPeriod.recover_excess_ferie; until then the ferie are left "
        "out and the other leave is settled"
    )
