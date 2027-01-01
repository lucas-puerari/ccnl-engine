"""The share of the FASC the members of the FAI do not owe: 3.1% less 0.6%."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.fund.health.association.rules import (
    ASSOCIATION_UNSTATED,
    association_notice,
    less_association_share,
)

_CODE = "fund_association_share"
_FUNDS = load_ccnl("logistica-trasporto-confetra").parameters.health_funds
(_FASC,) = [f for f in _FUNDS if f.code == "fasc"]
_OTHER = next(f for f in _FUNDS if f.code != "fasc")
_MEMBER = {_CODE: "not_due"}


def test_a_member_owes_the_rate_less_the_share() -> None:
    """2.5% in every period; the share of the worker and the fund stay."""
    fund = less_association_share(_FASC, _MEMBER)

    assert fund.employer is not None
    assert fund.employer.rate is not None
    assert _FASC.employer is not None
    assert _FASC.employer.rate is not None
    old, new = _FASC.employer.rate.periods, fund.employer.rate.periods
    assert {p.value for p in old} == {Decimal("0.031")}
    assert {p.value for p in new} == {Decimal("0.025")}
    assert [p.valid_from for p in new] == [p.valid_from for p in old]
    assert fund.employee == _FASC.employee
    assert fund.code == "fasc"


def test_the_whole_rate_is_the_default() -> None:
    """Not stated, or stated as due."""
    assert less_association_share(_FASC, {}) is _FASC
    assert less_association_share(_FASC, {_CODE: "due"}) is _FASC


def test_a_fund_without_the_share_or_the_rate_is_left_alone() -> None:
    """The option is of one fund; an amount that is no rate has no share."""
    assert less_association_share(_OTHER, _MEMBER) is _OTHER
    worker_only = _FASC.model_copy(update={"employer": None})
    assert less_association_share(worker_only, _MEMBER) is worker_only
    assert _FASC.employer is not None
    fixed = _FASC.model_copy(
        update={"employer": _FASC.employer.model_copy(update={"rate": None})}
    )
    assert less_association_share(fixed, _MEMBER) is fixed


def test_an_unstated_membership_has_a_notice() -> None:
    """One for the fund that has the share; it does not stop the run."""
    (notice,) = association_notice((_OTHER, _FASC), {})

    assert notice.code == ASSOCIATION_UNSTATED
    assert ASSOCIATION_UNSTATED == "contractual_fund_association_share_unstated"
    assert notice.message == (
        "fasc: the firm is charged the whole rate; 0.6% of the pay is not due "
        "from the members of the association the CCNL names; state "
        "EmployerProfile.options['fund_association_share']"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.FACT
    assert (notice.fact, notice.capability) == ("options", "contractual_funds")
    assert not notice.blocks


def test_unstated_membership_notice_does_not_block() -> None:
    """The notice explicitly leaves the result payable."""
    (notice,) = association_notice((_FASC,), {})

    assert notice.blocks is False


def test_a_stated_membership_has_none() -> None:
    """Either choice answers the notice."""
    assert association_notice((_FASC,), _MEMBER) == ()
    assert association_notice((_FASC,), {_CODE: "due"}) == ()
