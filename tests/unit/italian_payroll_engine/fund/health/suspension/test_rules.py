"""The funds whose contribution an unpaid leave suspends, and their notice.

Fondo Est, Regolamento delle attività art. 3: "Di norma nei periodi di
aspettativa non retribuita [...] l'Azienda non ha l'obbligo della contribuzione
al Fondo Est".  Eight CCNLs of the bundle enrol their workers in it; an
employer that goes on paying bears both shares: 15.00 in Commercio (13.00 and
2.00), 12.00 in Pubblici esercizi, which has no share of the worker.  Fontur
(Terme) has the same clause and a yearly amount.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.fund.health.default.policies import CAPABILITY
from italian_payroll_engine.fund.health.suspension.rules import (
    SUSPENDED,
    WELFARE_IN_LEAVE,
    suspend,
    suspension_notice,
)

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 7, 1)


def _funds(ccnl_id: str) -> dict[str, ContractualFund]:
    return {f.code: f for f in load_ccnl(ccnl_id).parameters.health_funds}


@pytest.mark.parametrize(
    ("ccnl_id", "whole"),
    [
        ("agenzie-viaggio-fiavet", "12.00"),
        ("autoscuole-unasca", "17.00"),
        ("commercio-confcommercio", "15.00"),
        ("dmo-federdistribuzione", "15.00"),
        ("fiori-recisi-ancef", "12.00"),
        ("ortofrutticoli-agrumari", "10.00"),
        ("pubblici-esercizi-fipe-angem", "12.00"),
        ("pubblici-esercizi-fipe-angem-ristorazione-collettiva", "12.00"),
    ],
)
def test_fondo_est_is_suspended(ccnl_id: str, whole: str) -> None:
    """The notice gives what an employer that goes on paying bears."""
    fund = _funds(ccnl_id)["fondo_est"]
    assert fund.suspended_in_unpaid_leave
    (notice,) = suspension_notice((fund,), _DAY)
    assert notice.message == (
        "the whole month is in an unpaid leave, which suspends the contribution "
        f"to fondo_est ({whole} EUR a month): no share is posted. Read as such: "
        "an absence no pay is due for, a parental leave, with the INPS "
        "indemnity too, and a sickness past the comporto; not a disciplinary "
        "suspension, a strike, a sickness within the comporto or a maternity "
        "leave. An employer that goes on paying, by its choice or by a union "
        "agreement, bears the whole amount: add it as an employer cost"
    )
    assert (notice.code, notice.capability) == (SUSPENDED, CAPABILITY)
    assert (notice.status, notice.cause, notice.blocks) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.RULE,
        False,
    )


def test_two_funds_are_both_named() -> None:
    """The funds in one notice, a comma between them."""
    fund = _funds("fiori-recisi-ancef")["fondo_est"]
    (notice,) = suspension_notice((fund, fund), _DAY)
    named = "fondo_est (12.00 EUR a month)"
    assert f"contribution to {named}, {named}: no share" in notice.message


def test_no_fund_no_notice() -> None:
    """Nothing suspended, nothing said."""
    assert suspension_notice((), _DAY) == ()


def test_fontur_is_suspended() -> None:
    """Terme: 120.00 and 24.00 a year, 12.00 a month (regulation art. 4 c. 4)."""
    fund = _funds("aziende-termali-federterme")["fontur_terme"]
    assert fund.suspended_in_unpaid_leave
    (notice,) = suspension_notice((fund,), _DAY)
    assert "contribution to fontur_terme (12.00 EUR a month): no" in notice.message


def test_aster_is_suspended() -> None:
    """Confesercenti: 13.00 and 2.00 (FAQ of the fund on its Regolamento)."""
    fund = _funds("terziario-confesercenti")["aster"]
    assert fund.suspended_in_unpaid_leave
    (notice,) = suspension_notice((fund,), _DAY)
    assert "contribution to aster (15.00 EUR a month): no" in notice.message


def test_the_other_funds_are_owed() -> None:
    """A fund whose rules do not free the firm is not flagged."""
    assert not _funds("commercio-confcommercio")["ebt"].suspended_in_unpaid_leave


_NO_CONTEXT = cast(
    "RunContext",
    SimpleNamespace(contract=SimpleNamespace(tctx=SimpleNamespace(competence=_DAY))),
)


def test_a_welfare_amount_stays_with_its_notice() -> None:
    """Federmeccanica art. 17: out only who is on leave for the whole period."""
    funds = _funds("metalmeccanico-federmeccanica")
    welfare, health = funds["flexible_benefits"], funds["metasalute"]
    owed, (notice,) = suspend(_NO_CONTEXT, (health, welfare), unpaid_leave=True)
    assert owed == (health, welfare)
    assert notice.message == (
        "flexible_benefits is charged and the whole month is in an unpaid leave: "
        "it is not due if the leave, neither paid nor indemnified, lasts the "
        "whole period of the clause, which ends on 31 December. In that case name "
        "it in Employment.funds_paid_this_year, and the run leaves it out. A "
        "leave with an indemnity, as a parental leave paid by INPS, keeps the "
        "right"
    )
    assert (notice.code, notice.capability) == (WELFARE_IN_LEAVE, CAPABILITY)
    assert (notice.status, notice.cause, notice.blocks) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
        False,
    )


def test_two_welfare_amounts_are_both_named() -> None:
    """A comma between them."""
    fund = _funds("metalmeccanico-confapi")["flexible_benefits"]
    _, (notice,) = suspend(_NO_CONTEXT, (fund, fund), unpaid_leave=True)
    assert notice.message.startswith("flexible_benefits, flexible_benefits is charged")


def test_no_welfare_notice_without_the_leave_or_the_amount() -> None:
    """A month worked, or a month that charges no welfare, says nothing."""
    funds = _funds("metalmeccanico-federmeccanica")
    welfare, health = funds["flexible_benefits"], funds["metasalute"]
    assert suspend(_NO_CONTEXT, (welfare,), unpaid_leave=False) == ((welfare,), ())
    assert suspend(_NO_CONTEXT, (health,), unpaid_leave=True) == ((health,), ())
