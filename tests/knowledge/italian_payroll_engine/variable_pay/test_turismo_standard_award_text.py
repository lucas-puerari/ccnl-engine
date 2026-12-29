"""Turismo (Federalberghi), the national amounts of the premio di risultato.

Renewal of 5 July 2024, art. 13 cc. 1-9 (PDF pp. 10-11, read on the page
images): "sono stanziati i seguenti importi lordi", A and B 296,00, 1-3
251,00, 4-5 222,00, 6S-7 178,00.  C. 3 ties them to the objectives and c. 4
to the dates "stabilite nei contratti integrativi"; c. 7 "Il premio non è
utile ai fini del calcolo di nessun istituto di legge o contrattuale [...]
ivi compreso il trattamento di fine rapporto"; c. 8 "Il premio è assorbito,
sino a concorrenza, da ogni trattamento economico individuale o collettivo
aggiuntivo [...] riconosciuto successivamente al 1° luglio 2024".

The employer works the amount out and states it as a ``BonusEvent``.  A
level 4 with 100.00 granted in 2025 is due 222.00 - 100.00 = 122.00.

Level 4, June 2026, 222.00: the worker's contributions go from 165.47 to
187.13, 21.66 more, and 200.34 is taxable.  The substitute tax of 1% is
2.00; with the ordinary tax the marginal IRPEF is more.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("turismo-federalberghi")

_Kind = Literal["bonus", "productivity_bonus"]


def _june(
    level: str, due: str | None, kind: _Kind = "productivity_bonus"
) -> PeriodResult:
    paid = () if due is None else (BonusEvent(date(2026, 6, 10), Decimal(due), kind),)
    return regular_period(
        ccnl_id="turismo-federalberghi",
        level_code=level,
        month=6,
        events=paid,
        prior_year=PriorYearTaxFacts(employment_income=Decimal(24000)),
    )


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.parametrize(
    ("level", "due"),
    [("A", "296"), ("3", "251"), ("4", "222"), ("6s", "178"), ("4", "122")],
    ids=["A-296", "3-251", "4-222", "6s-178", "4-absorbed-122"],
)
def test_the_award_is_paid_outside_every_institute(level: str, due: str) -> None:
    """Paid whole; no TFR on it but the 0.50% of the fund, no more ratei."""
    plain, paid = _june(level, None), _june(level, due)
    tfr = _account(paid, AccountKind.TFR_ACCRUAL) - _account(
        plain, AccountKind.TFR_ACCRUAL
    )

    assert paid.period_gross - plain.period_gross == Decimal(due)
    assert abs(tfr + Decimal(due) * Decimal("0.005")) <= Decimal("0.01")
    assert paid.extra_months == plain.extra_months


@pytest.mark.parametrize(
    ("kind", "substitute"),
    [("productivity_bonus", "2.00"), ("bonus", "0")],
    ids=["substitute", "ordinary"],
)
def test_the_tax_follows_the_agreement(kind: _Kind, substitute: str) -> None:
    """INPS on both; 1% of 200.34 only when the agreement meets the conditions."""
    plain, paid = _june("4", None), _june("4", "222", kind)
    inps, ordinary = AccountKind.EMPLOYEE_CONTRIBUTIONS, AccountKind.ORDINARY_TAX

    assert _account(paid, inps) - _account(plain, inps) == Decimal("21.66")
    assert _account(paid, AccountKind.SUBSTITUTE_TAX) == Decimal(substitute)
    raised = _account(paid, ordinary) > _account(plain, ordinary)
    assert raised is (kind == "bonus")
