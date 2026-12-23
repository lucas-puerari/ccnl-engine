"""The pay on which a worker who resigns without notice owes the notice.

Farmacie private and rurali (H121, 7 September 2021): art. 75 (PDF p. 28)
withholds "una somma corrispondente alla retribuzione di fatto del periodo di
mancato preavviso", without the ratei that art. 69 (p. 27) adds to the
indemnity of the employer, "comprensiva dei ratei di 13a e 14a mensilità".
Agenti immobiliari art. 177 (p. 103) names the ratei for both.

By hand, level 1, hired on 1 June 2025, out on 10 March 2026, the EDR 10.33
on 13 months and the rest on 14, three months of notice:

- private 1429.19 + 530.45 + 10.33 = 1969.97; x 3 = 5909.91; with the ratei
  (1969.97 x 14 - 10.33) / 12 x 3 = 6892.31;
- rurali 1372.02 + 530.45 + 10.33 = 1912.80; x 3 = 5738.40; with the ratei
  6692.22.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.period.inputs import TerminationCause
from tests.knowledge.ccnl_engine.termination.builders import Leaver, terminate

_ACT = date(2026, 3, 10)
_HIRED = date(2025, 6, 1)


def _amount(ccnl_id: str, level: str, cause: TerminationCause) -> tuple[str, Decimal]:
    result = terminate(Leaver(ccnl_id, level, _HIRED), _ACT, cause)
    (found,) = [
        d for d in result.decisions if d.capability == "termination_notice" and d.amount
    ]
    assert found.amount is not None
    return found.reason_code, found.amount


@pytest.mark.census("farmacie-private-h121")
def test_farmacie_private_debt_is_without_the_ratei() -> None:
    """5909.91 withheld from the worker, 6892.31 owed by the employer."""
    ccnl_id = "farmacie-private-h121"

    assert _amount(ccnl_id, "1", TerminationCause.RESIGNATION) == (
        "notice_withheld_from_worker",
        Decimal("5909.91"),
    )
    assert _amount(ccnl_id, "1", TerminationCause.DISMISSAL) == (
        "notice_indemnity_due",
        Decimal("6892.31"),
    )


@pytest.mark.census("farmacie-rurali-sussidiate-h121")
def test_farmacie_rurali_debt_is_without_the_ratei() -> None:
    """5738.40 withheld from the worker, 6692.22 owed by the employer."""
    ccnl_id = "farmacie-rurali-sussidiate-h121"

    assert _amount(ccnl_id, "1", TerminationCause.RESIGNATION) == (
        "notice_withheld_from_worker",
        Decimal("5738.40"),
    )
    assert _amount(ccnl_id, "1", TerminationCause.DISMISSAL) == (
        "notice_indemnity_due",
        Decimal("6692.22"),
    )


def test_the_debt_holds_the_ratei_where_the_clause_names_them() -> None:
    """Agenti immobiliari level II, thirty days: 2206.00 x 14 / 12."""
    ccnl_id = "agenti-immobiliari-fiaip"

    assert _amount(ccnl_id, "II", TerminationCause.RESIGNATION) == (
        "notice_withheld_from_worker",
        Decimal("2573.67"),
    )
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.notice is not None
    assert not work.notice.worker_debt_without_ratei
