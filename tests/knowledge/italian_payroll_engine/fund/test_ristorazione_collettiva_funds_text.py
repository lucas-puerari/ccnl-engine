"""Ristorazione collettiva: EBT, Fondo Est, Qu.A.S. and Quadrifor.

CCNL of 8 February 2018 and renewal of 5 June 2024:

- art. 24 (PDF p. 40), "Settori" and "l'azienda" without distinction: 0.20% of
  the employer and 0.20% of the worker, "per quattordici mensilità"; not paid,
  "un elemento distinto della retribuzione [...] pari allo 0,60%";
- art. 186 cc. 3-5 (renewal p. 17), "i lavoratori dipendenti da aziende dei
  Settori": 12 EUR a month, 15 from 2027, and at the enrolment 15, or 8 for a
  part time; c. 8 (p. 18): a fixed term over three months joins on request;
- art. 153 (p. 15): Qu.A.S. for the quadri, 340 EUR a year, 20 more from 2025
  and 20 more from 2026, and 50 of the worker;
- art. 155 (PDF pp. 114-115): Quadrifor, 50 and 25, only when named (c. 3).

Level 4 in August 2026, 1,652.69: 0.20% is 3.31, 0.60% is 9.92.  Quadro A,
2,397.19: 0.20% is 4.79; 380 / 12 = 31.67 and 50 / 12 = 4.17; 50 / 12 = 4.17
and 25 / 12 = 2.08.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import FixedTerm, WeeklyHours
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, run

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

_OLD = date(2025, 1, 1)
_AUGUST = date(2026, 8, 1)


def _funds(
    funds: set[str], hired: date = _OLD, **employment: object
) -> dict[str, Decimal]:
    result = run(
        8,
        ccnl=CATERING,
        hired=hired,
        employment=employment,
        employer={"contractual_funds": frozenset(funds)},
    )
    return {
        i.item_id.replace("_2026-08-regular", "").removeprefix("allowance_"): i.amount
        for i in result.pay_items
        if any(code in i.item_id for code in ("ebt", "fondo_est", "quas", "quadrifor"))
        and "solidarity" not in i.item_id
    }


def test_the_bilateral_body_is_paid_half_each() -> None:
    """0.20% of 1,652.69 from each side, and the 12 EUR of Fondo Est."""
    assert _funds({"ebt", "fondo_est"}) == {
        "ebt_er": Decimal("3.31"),
        "ebt_emp": Decimal("3.31"),
        "fondo_est_er": Decimal("12.00"),
    }


def test_an_employer_that_pays_neither_owes_the_two_elements() -> None:
    """0.60% for the bilateral body, 16 EUR for the health fund."""
    assert _funds(set()) == {
        "ebt_element": Decimal("9.92"),
        "fondo_est_element": Decimal("16.00"),
    }


@pytest.mark.parametrize(
    ("hours", "share"), [(40, "27.00"), (20, "20.00")], ids=["full-time", "part-time"]
)
def test_the_month_of_hiring_adds_the_enrolment_quota(hours: int, share: str) -> None:
    """12 + 15 on a full time, 12 + 8 on a part time."""
    paid = _funds(
        {"ebt", "fondo_est"},
        _AUGUST,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        funds_joined_before=frozenset(),
    )
    assert paid["fondo_est_er"] == Decimal(share)


@pytest.mark.parametrize(
    ("term", "asked", "enrolled"),
    [
        (date(2026, 12, 31), True, True),
        (date(2026, 12, 31), False, False),
        (date(2026, 10, 31), True, False),
    ],
    ids=["on-request", "not-asked", "three-months"],
)
def test_a_fixed_term_joins_the_health_fund_on_request(
    term: date, *, asked: bool, enrolled: bool
) -> None:
    """C. 8: an initial term over three months and the worker's request."""
    paid = _funds(
        {"ebt", "fondo_est"},
        _AUGUST,
        contract_type=FixedTerm(renewals=0, term_ends_on=term),
        fund_opt_ins=frozenset({"fondo_est"} if asked else ()),
    )
    assert ("fondo_est_er" in paid) is enrolled


def test_the_quadri_have_their_own_funds() -> None:
    """Qu.A.S. at 380 EUR a year, Quadrifor when named, no Fondo Est."""
    named = {"ebt", "quas", "quadrifor"}
    paid = _funds(named, level_code="Qa")
    assert paid == {
        "ebt_er": Decimal("4.79"),
        "ebt_emp": Decimal("4.79"),
        "quas_er": Decimal("31.67"),
        "quas_emp": Decimal("4.17"),
        "quadrifor_er": Decimal("4.17"),
        "quadrifor_emp": Decimal("2.08"),
    }
    unnamed = _funds({"ebt", "quas"}, level_code="Qa")
    assert not any(code.startswith("quadrifor") for code in unnamed)
