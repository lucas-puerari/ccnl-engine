"""Ratei liquidated at the termination: their earnings and the bases they enter."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
    settle_extra_months,
)
from italian_payroll_engine.pay_item.facade import CompetencePeriod, ExtraMonthEarning
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    _Rule,
)

_D = Decimal
_PAID = date(2026, 6, 27)


def _edr(*, tfr_relevant: bool) -> Allowance:
    monthly = TimeSeries(
        periods=(
            ValidityPeriod(
                value=_D(120), valid_from=date(2024, 1, 1), valid_until=None
            ),
        )
    )
    return Allowance(
        code="edr",
        description="EDR",
        monthly=monthly,
        months_per_year=14,
        tfr_relevant=tfr_relevant,
    )


_CHAIN = MonthlyPayChain(
    base=_D(1200), seniority=_D(60), allowances=((_edr(tfr_relevant=False), _D(120)),)
)


def _accrual(kind: ExtraMonthKind, months: int, year: int = 2026) -> ExtraMonthAccrual:
    start = date(year, 1, 1)
    return ExtraMonthAccrual(
        kind=kind, window=AccrualWindow(start, start, date(year, 12, 31)), months=months
    )


def _settle(
    settlements: tuple[ExtraMonthAccrual, ...],
    *,
    resolver: PolicyResolver | None = None,
    chains: tuple[MonthlyPayChain, ...] = (),
) -> ExtraMonthSettlement:
    return settle_extra_months(
        settlements,
        _CHAIN,
        CompetencePeriod(year=2026, month=6),
        _PAID,
        "2026-06-regular",
        resolver if resolver is not None else load_policy_resolver(),
        PolicyContext(year=2026, as_of=_PAID),
        chains=chains,
    )


def _earnings(settled: ExtraMonthSettlement) -> list[ExtraMonthEarning]:
    return [i for i in settled.items if isinstance(i, ExtraMonthEarning)]


@pytest.mark.parametrize(
    ("thirteenth_months", "chains", "first", "second"),
    [
        pytest.param(
            1,
            (_CHAIN, replace(_CHAIN, base=_D(2400))),
            _D("115.00"),
            _D("645.00"),
            id="own-chain",
        ),
        # Six twelfths of base, seniority and EDR: 690.00, as month 13 or 14.
        pytest.param(6, (), _D("690.00"), _D("345.00"), id="whole-chain"),
    ],
)
def test_each_extra_month_pays_its_ratei_of_its_own_chain(
    thirteenth_months: int,
    chains: tuple[MonthlyPayChain, ...],
    first: Decimal,
    second: Decimal,
) -> None:
    """One twelfth of (1200 + 60 + 120) and three of (2400 + 60 + 120)."""
    settled = _settle(
        (
            _accrual(ExtraMonthKind.THIRTEENTH, thirteenth_months),
            _accrual(ExtraMonthKind.FOURTEENTH, 3),
        ),
        chains=chains,
    )

    assert [(i.month_number, i.amount) for i in _earnings(settled)] == [
        (13, first),
        (14, second),
    ]
    assert [i.source for i in _earnings(settled)] == [
        f"ratei: {thirteenth_months}/12",
        "ratei: 3/12",
    ]
    assert [(e.amount, e.policy_decision_id) for e in settled.entries] == [
        (first, "it/earning/extra_month"),
        (second, "it/earning/extra_month"),
    ]


def test_prior_extra_month_offsets_only_the_fourteenth_at_its_accrued_fraction() -> (
    None
):
    """At three twelfths, subtract €30 of the €120 credit only from month 14."""
    rule = load_ccnl(
        "studi-professionali-confprofessioni"
    ).parameters.fourteenth_prior_extra_offset
    assert rule is not None
    settled = settle_extra_months(
        (
            _accrual(ExtraMonthKind.THIRTEENTH, 3),
            _accrual(ExtraMonthKind.FOURTEENTH, 3),
        ),
        _CHAIN,
        CompetencePeriod(year=2026, month=6),
        _PAID,
        "2026-06-regular",
        load_policy_resolver(),
        PolicyContext(year=2026, as_of=_PAID),
        fourteenth_offset=rule,
        employment=EmploymentPeriod(rule.entry_on),
        prior_extra_month_amount=_D(120),
    )

    assert [(i.month_number, i.amount) for i in _earnings(settled)] == [
        (13, _D("345.00")),
        (14, _D("315.00")),
    ]


def test_same_kind_windows_keep_distinct_items_for_a_post_entry_hire() -> None:
    """The hire misses the historic offset; 3/12 and 6/12 of €1,380 stay payable."""
    kind = ExtraMonthKind.FOURTEENTH
    rule = load_ccnl(
        "studi-professionali-confprofessioni"
    ).parameters.fourteenth_prior_extra_offset
    assert rule is not None
    settled = settle_extra_months(
        (_accrual(kind, 3, 2025), _accrual(kind, 6)),
        _CHAIN,
        CompetencePeriod(year=2026, month=6),
        _PAID,
        "2026-06-regular",
        load_policy_resolver(),
        PolicyContext(year=2026, as_of=_PAID),
        rule.model_copy(update={"entry_on": date(2025, 1, 1)}),
        EmploymentPeriod(date(2025, 1, 2)),
        _D(120),
    )
    assert [(i.item_id, i.amount) for i in settled.items] == [
        ("extra_month_fourteenth_2025-12_2026-06-regular", _D(345)),
        ("extra_month_fourteenth_2026-06-regular", _D(690)),
    ]


def test_the_ratei_enter_every_base_but_the_edr_stays_out_of_the_tfr() -> None:
    """INPS and IRPEF take the whole ratei; the TFR leaves the EDR out."""
    settled = _settle((_accrual(ExtraMonthKind.THIRTEENTH, 6),))

    assert settled.inps_base == _D("690.00")
    assert settled.irpef_base == _D("690.00")
    assert settled.tfr_base == _D("630.00")


def test_a_policy_outside_the_bases_leaves_them_at_zero() -> None:
    """Exempt and excluded from INPS and TFR: the ratei are paid, untaxed."""
    resolver = PolicyResolver([
        _Rule(
            policy_id="test/extra_month_exempt",
            policy_version="1",
            kinds=("extra_month_earning",),
            effective_from=date(2026, 1, 1),
            effective_until=None,
            tax="exempt",
            contribution="excluded",
            tfr="excluded",
            cost="employee_cash",
            legal_basis="Test policy",
        ),
    ])
    settled = _settle((_accrual(ExtraMonthKind.THIRTEENTH, 6),), resolver=resolver)

    assert settled.items
    assert (settled.inps_base, settled.tfr_base, settled.irpef_base) == (
        _D(0),
        _D(0),
        _D(0),
    )


def test_no_qualifying_month_settles_nothing() -> None:
    """Zero months accrued pays no earning and needs no policy."""
    assert _settle((_accrual(ExtraMonthKind.THIRTEENTH, 0),)) == ExtraMonthSettlement()


def test_the_settlement_adds_to_the_bases_and_issues_of_the_run() -> None:
    """Each base grows by the settled amount; the issues are appended."""
    issue = CalculationIssue(
        code="x",
        capability="base_salary",
        message="m",
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.RULE,
    )
    totals = _EventTotals(
        inps_base=_D(10),
        tfr_base=_D(20),
        irpef_base=_D(30),
        fringe_value=_D(0),
        fringe_inps=_D(0),
        fringe_irpef=_D(0),
        substitute_base=_D(0),
        renewal_taxed=_D(40),
    )
    settled = ExtraMonthSettlement(
        inps_base=_D(1),
        tfr_base=_D(2),
        irpef_base=_D(3),
        issues=(issue,),
        renewal_taxed=_D(4),
    )

    added = settled.added_to(totals)

    assert (added.inps_base, added.tfr_base, added.irpef_base) == (
        _D(11),
        _D(22),
        _D(33),
    )
    assert added.issues == (issue,)
    assert added.renewal_taxed == _D(44)
    assert added.renewal is None


def test_the_decision_of_the_renewal_survives_the_other_settlements() -> None:
    """The run keeps the decision whichever part brings it."""
    zero = _D(0)
    totals = _EventTotals(zero, zero, zero, zero, zero, zero, zero)
    decision = CalculationDecision(
        capability="rinnovo_substitute_tax",
        status=CalculationStatus.FINAL,
        reason_code="r",
        rule="r",
        rule_version="2026",
        amount=zero,
    )

    settled = ExtraMonthSettlement(renewal=decision).added_to(totals)

    assert settled.renewal is decision
    assert ExtraMonthSettlement().added_to(settled).renewal is decision


@pytest.mark.parametrize("kind", list(ExtraMonthKind))
def test_the_month_number_follows_the_kind(kind: ExtraMonthKind) -> None:
    """A quattordicesima is month 14, any other extra month 13."""
    (item,) = _earnings(_settle((_accrual(kind, 12),)))

    assert item.month_number == (14 if kind is ExtraMonthKind.FOURTEENTH else 13)
