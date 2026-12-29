"""Commercio, Fon.Te.: the fee of the enrolment, once, in the month of joining.

Fon.Te., operating instructions of 28 November 2025, p. 11: "Le spese di
adesione da pagare una tantum, al momento dell'iscrizione per ciascun
iscritto esplicito o tacito da inserire nella prima distinta di
contribuzione utile [...] 15,50 EUR, di cui EUR 11,88 a carico del datore di
lavoro ed EUR 3,62 a carico del lavoratore"; the 2026 text, Allegato 10
point 4, sets the same split in lire (30,000, of which 7,000 of the worker).

Level 4 hired on 1 January 2026, enrolled at the minimum 0.55%: the month
the worker joins adds 11.88 to the employer contribution and 3.62 to the
worker's; a member who joined with an earlier employer owes none.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.builders_configuration import commercio_l4
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("commercio-confcommercio")

_JOINED_BEFORE = date(2025, 6, 1)


def _run(month: int, enrolled_on: date | None) -> PeriodResult:
    enrolment = PensionFundEnrolment(
        "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=enrolled_on
    )
    employment = replace(commercio_l4(), pension_fund=enrolment)
    return regular_period(employment=employment, month=month)


def _fund(result: PeriodResult) -> dict[str, Decimal]:
    run_id = result.run.run_id if result.run is not None else ""
    return {
        i.item_id.removesuffix(f"_{run_id}"): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("pension_fund_", "pension_solidarity"))
    }


def _blockers(result: PeriodResult) -> set[tuple[str, str | None]]:
    return {(i.code, i.fact) for i in result.issues if i.blocks}


def test_the_month_of_joining_adds_the_fee() -> None:
    """March: 11.88 more of the employer, 3.62 more of the worker."""
    joined = _fund(_run(3, date(2026, 3, 12)))
    member = _fund(_run(3, _JOINED_BEFORE))
    assert joined["pension_fund_employer"] - member["pension_fund_employer"] == (
        Decimal("11.88")
    )
    assert joined["pension_fund_employee"] - member["pension_fund_employee"] == (
        Decimal("3.62")
    )


def test_the_fee_is_charged_once() -> None:
    """April, after joining in March, owes the rates alone."""
    assert _fund(_run(4, date(2026, 3, 12))) == _fund(_run(4, _JOINED_BEFORE))


def test_the_month_of_hiring_needs_the_day_of_joining() -> None:
    """January, the hiring: a new hire may join now; the day is a fact."""
    assert ("pension_fund_enrolled_on_unknown", "enrolled_on") in _blockers(
        _run(1, None)
    )
    assert not {c for c, _ in _blockers(_run(1, _JOINED_BEFORE))} & {
        "pension_fund_enrolled_on_unknown"
    }


def test_a_later_month_does_not_ask_for_it() -> None:
    """March, two months after the hiring, has no blocker of the fee."""
    assert "pension_fund_enrolled_on_unknown" not in {
        code for code, _ in _blockers(_run(3, None))
    }
