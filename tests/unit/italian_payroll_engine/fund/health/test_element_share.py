"""The share of a fund's elemento distinto a run pays.

Vigilanza FEDERDAT servizi fiduciari arts. 21 and 64: the elements are owed
"per 14 mensilità" in a section with a tredicesima only, so a regular run
pays 13/12 of the element and the tredicesima the element once.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.fund.health.services import _element
from italian_payroll_engine.run.models import RunKind

_FUND = next(
    f
    for f in load_ccnl("vigilanza-privata-federdat-sf").parameters.health_funds
    if f.code == "ebilav"
)


@pytest.mark.parametrize(
    ("extra_payments", "on_extra", "extra_run", "share"),
    [
        (1, True, False, Decimal(13) / 12),
        (0, True, False, Decimal(1)),
        (2, True, False, Decimal(14) / 12),
        (1, True, True, Decimal(1)),
        (1, False, True, Decimal(0)),
    ],
)
def test_the_share_of_the_run(
    extra_payments: int, on_extra: bool, extra_run: bool, share: Decimal
) -> None:
    """A twelfth of each extra payment on a regular run, one on the 13th."""
    fund = _FUND.model_copy(
        update={
            "alternative_extra_payments": extra_payments,
            "alternative_extra_months": on_extra,
        }
    )
    assert fund.element_share(extra_run=extra_run) == share


def test_the_section_owes_one_more_payment() -> None:
    """Both FEDERDAT SF elements carry the fourteenth."""
    assert _FUND.alternative_extra_payments == 1


@pytest.mark.parametrize("payments", [-1, 3])
def test_the_extra_payments_are_bounded(payments: int) -> None:
    """At most the two payments a 12-payment CCNL can miss."""
    with pytest.raises(ValidationError, match="alternative_extra_payments"):
        ContractualFund.model_validate({
            **_FUND.model_dump(),
            "alternative_extra_payments": payments,
        })


def test_an_element_of_the_regular_months_is_not_on_an_extra_one() -> None:
    """A fund due on the 13th whose element is not: omitted, it owes nothing."""
    fund = _FUND.model_copy(update={"alternative_extra_months": False})
    ctx = SimpleNamespace(
        proration=SimpleNamespace(idle=False), run_kind=RunKind.THIRTEENTH
    )
    assert _element(ctx, fund) == ExtraMonthSettlement()  # type: ignore[arg-type]
