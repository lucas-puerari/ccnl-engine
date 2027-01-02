"""Portieri Confedilizia: the end of the employment.

Agreement of 30 October 2025.  Art. 132 (PDF p. 79): three months of notice with
lodging, 45 days without, an indemnity "calcolata secondo il disposto dell'art.
2121 cod. civ.", which counts "l'equivalente [...] dell'alloggio".  Art. 133:
twelve months at the elimination of the porterage.  Art. 143 c. 4 (p. 83): "In
caso di risoluzione del rapporto di lavoro che intervenga entro un anno dal
trasferimento di proprietà o dalla formazione del condominio [...] i termini di
preavviso [...] sono raddoppiati".  Art. 134 c. 6 (p. 80): advances of the TFR.

By hand, two scatti.  An A2 has 1,260.42, and with the thirteenth 1,365.455 a
month; the lodging is worth 19.34 + 1.72 + 1.72 = 22.78, twelve times a year:
1,388.235.  An A3 has 1,379.32: 1,494.263 with the thirteenth.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    TfrFundBalance,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.portieri_cases import (
    HIRED,
    ended,
    item,
    month,
)

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_END = date(2026, 4, 30)
_CHANGED = date(2025, 6, 1)


@pytest.mark.parametrize(
    ("level", "changed", "ground", "due"),
    [
        ("A2", None, None, "4164.71"),
        ("A2", _CHANGED, None, "8329.41"),
        ("A2", _CHANGED, DismissalGround.CLOSURE, "16658.82"),
        ("A3", None, None, "2241.40"),
        ("A3", _CHANGED, None, "4482.79"),
        ("A3", date(2025, 4, 1), None, "2241.40"),
    ],
    ids=[
        "lodging",
        "lodging-new-owner",
        "porterage-eliminated",
        "no-lodging",
        "no-lodging-new-owner",
        "owner-of-over-a-year",
    ],
)
def test_the_notice_in_lieu(
    level: str, changed: date | None, ground: DismissalGround | None, due: str
) -> None:
    """3, 6 and 12 months of 1,388.235; 45 and 90 days of 1,494.263 / 30."""
    result = month(
        level,
        4,
        NoticeIndemnityEvent(_END, ownership_changed_on=changed),
        employment_period=ended(_END, ground=ground),
    )

    assert item(result, "2026-04-regular_evt0") == Decimal(due)


def test_a_porter_who_leaves_owes_the_plain_notice() -> None:
    """The change of the owner doubles the notice of the employer alone.

    An A3 owes 45 days of 1,494.263 / 30, 2,241.40, out of a net that a TFR of
    9,000.00 brings above twice as much.
    """
    end = date(2026, 1, 31)

    result = month(
        "A3",
        1,
        NoticeIndemnityEvent(
            end, withheld_from_worker=True, ownership_changed_on=_CHANGED
        ),
        TerminationTFREvent(end),
        employment_period=ended(end, TerminationCause.RESIGNATION),
        tfr_fund=TfrFundBalance(2025, Decimal(9000), advances=Decimal(0)),
    )

    assert item(result, "notice_worker_debt") == Decimal("2241.40")
    assert "notice_worker_debt_residual" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("advance", "taxable", "withheld", "tax"),
    [("0", "0", "0", "1224.46"), ("3000", "2750", "632.50", "1229.75")],
    ids=["none", "half"],
)
def test_the_advance_comes_off_the_tfr(
    advance: str, taxable: str, withheld: str, tax: str
) -> None:
    """An A3 hired in January 2020 leaves in January 2026 with 6,000.00 left.

    January adds 1,644.58 / 13.5 less 0.50% of 1,777.71, 112.93; the fund grows
    by 21.78 less 17%, 18.08: 6,131.01.  The tax at 23%, over 73 months:

    - 5,500.00 + 112.93 = 5,612.93: 1,290.97 less 66.51 of D.M. 20 March 2008;
    - with the 2,750.00 of the advance 8,362.93: 1,923.47 less 61.22 and the
      632.50 withheld on it.
    """
    end = date(2026, 1, 31)
    fund = TfrFundBalance(
        2025,
        Decimal(6000),
        revaluations=Decimal(500),
        advances=Decimal(advance),
        advances_taxable=Decimal(taxable),
        advances_tax=Decimal(withheld),
    )

    result = month(
        "A3",
        1,
        TerminationTFREvent(end),
        employment_period=ended(end, TerminationCause.RESIGNATION),
        tfr_fund=fund,
    )

    def posted(account: AccountKind) -> Decimal:
        rows = (e.amount for e in result.ledger_entries if e.account is account)
        return sum(rows, Decimal(0))

    assert posted(AccountKind.TFR_SETTLEMENT) == Decimal("6131.01")
    assert posted(AccountKind.SEPARATE_TAX) == Decimal(tax)


def test_a_new_parent_who_resigns_has_the_indemnity() -> None:
    """Art. 99 c. 1 (p. 64): in the months a dismissal is forbidden.

    "compete alla lavoratrice una indennità pari a quella spettante in caso di
    preavviso": the 45 days of an A3; without the case, nothing.
    """
    paid = [
        item(
            month(
                "A3",
                4,
                NoticeIndemnityEvent(_END),
                employment_period=EmploymentPeriod(
                    HIRED,
                    _END,
                    TerminationCause.RESIGNATION,
                    None if case else False,
                    naspi_case=case,
                ),
            ),
            "2026-04-regular_evt0",
        )
        for case in (NaspiCase.PROTECTED_MATERNITY, None)
    ]

    assert paid == [Decimal("2241.40"), None]


@pytest.mark.parametrize(
    ("level", "hired", "due"),
    [
        ("B5", HIRED, "649.78"),
        ("C1", HIRED, "7922.72"),
        ("C1", date(2023, 1, 1), "5231.27"),
        ("D1", HIRED, "2372.34"),
        ("D3", HIRED, "2370.19"),
    ],
    ids=["b5", "c1-over-five-years", "c1-up-to-five-years", "d1", "d3"],
)
def test_the_notice_in_lieu_of_the_other_workers(
    level: str, hired: date, due: str
) -> None:
    """Arts. 135, 137 and 139 (pp. 80-82): 14, 90 or 60, and 45 calendar days.

    A day is a thirtieth of the month with its thirteenth: B5 1,264.51 and 20.76;
    C1 2,236.10, 155.00 and 46.66, or 23.33; D1 1,459.90; D3 1,458.58.
    """
    result = month(
        level,
        4,
        NoticeIndemnityEvent(_END),
        employment_period=ended(_END, hired=hired),
    )

    assert item(result, "2026-04-regular_evt0") == Decimal(due)
