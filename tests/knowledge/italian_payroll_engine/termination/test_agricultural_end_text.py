"""Operai agricoli e florovivaisti: the end, the funds and what is withheld.

R is the renewal of 28 May 2026, C the CCNL of 23 May 2022 (PDF pages).

- Art. 15 (C p. 20): in the probation the employment ends without notice.  Art. 77
  (C p. 69-70): two months of notice of the firm and one of the worker.
- Art. 58 (R p. 35): the TFR of art. 2120 of the civil code.  Allegato 14 (R p. 64):
  that of a fixed-term worker at the end of the last employment of the year.
- Art. 60 (R p. 36): Agrifondo, the whole TFR of who was first employed after 28
  April 1993, 2% of the pay of the others.
- Arts. 7 and 50 (C p. 10-11, R p. 30): EBAN 0.30%, or 13.00 euro a month, out of the
  TFR.  Art. 8 (R p. 7): the provincial funds.
- Art. 47 (C p. 51): the tools lost are withheld.  Art. 89 (C p. 76): the union dues.
- Art. 88 (C p. 76): the contributo contrattuale, whose "modalità ed entità" are
  "determinate da appositi accordi".

Area 2 hired in January 2020, March 2026: 1,364.33 and 52.47 for San Giuseppe.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import BilateralFundEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FundRate,
    FundRateBase,
    PensionFundEnrolment,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
    agri_run,
    otd_run,
    posted,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_LAST = date(2026, 3, 31)


def _worker(hired: date = date(2020, 1, 1)) -> Leaver:
    return Leaver(AGRI, "Area2", hired, WorkerCategory.OPERAIO, subsector="agricoli")


@pytest.mark.parametrize(
    ("cause", "reason", "paid"),
    [
        (TerminationCause.DISMISSAL, "notice_indemnity_due", "3131.25"),
        (TerminationCause.DEATH, "notice_indemnity_due", "3131.25"),
        (TerminationCause.RESIGNATION, "notice_withheld_from_worker", "1538.66"),
    ],
)
def test_the_notice(cause: TerminationCause, reason: str, paid: str) -> None:
    """Two months and one from 31 March, the day of the act, itself worked.

    A month is 1,364.33 x 14 / 12 = 1,591.72; 60 days of 61, x 2 = 3,131.25, and 29
    of 30 = 1,538.66.  "La stessa indennità è dovuta [...] per morte dell'operaio".
    """
    assert decision(terminate(_worker(), _LAST, cause), reason).amount == D(paid)


def test_no_notice_in_the_probation() -> None:
    """Hired on 2 March, dismissed within the twenty days of work of the area."""
    result = terminate(
        _worker(date(2026, 3, 2)),
        date(2026, 3, 20),
        probation_until=date(2026, 3, 27),
    )

    assert not [i for i in result.pay_items if "notice" in i.kind]


def _tfr(result: PeriodResult) -> Decimal:
    return posted(result)["tfr"]


def test_the_tfr() -> None:
    """1,416.80 / 13.5 less 0.50% = 104.95 - 7.09; 8.63% of 787.13 whole at a term."""
    assert _tfr(agri_run()) == D("97.86")
    assert _tfr(otd_run("100")) == D("67.93")


@pytest.mark.parametrize(
    ("share", "paid"),
    [("1", "97.86"), ("0.2896", "28.34")],
    ids=["whole", "2-per-cent"],
)
def test_the_tfr_to_agrifondo(share: str, paid: str) -> None:
    """The quota of the month in the fund: 97.86 whole, or 2% of 1,416.80."""
    enrolled = PensionFundEnrolment(
        "AGRIFONDO",
        D("0.01"),
        tfr_to_fund=True,
        tfr_share=D(share),
    )
    result = agri_run(pension_fund=enrolled)
    moved = [
        e.amount
        for e in result.ledger_entries
        if e.account is AccountKind.PENSION_FUND_TFR
    ]

    assert sum(moved) == D(paid)


@pytest.mark.parametrize(
    ("funds", "paid", "tfr"),
    [
        (frozenset({"eban"}), ["4.25", "0.43"], "97.86"),
        (frozenset(), ["13.00"], "97.80"),
    ],
    ids=["paid", "not-paid"],
)
def test_eban(funds: frozenset[str], paid: list[str], tfr: str) -> None:
    """0.30% of 1,416.80 and 10% of solidarity, or 13.00 euro, out of the TFR.

    The 13.00 are INPS base, and 0.06 more of the 0.50% comes off.
    """
    result = agri_run(firm={"contractual_funds": funds})
    found = [str(a) for a in amounts(result, "eban")]

    assert found == paid
    assert _tfr(result) == D(tfr)


@pytest.mark.parametrize(
    ("firm", "worker", "paid"),
    [("0.003", "0.003", ["3.08", "3.08"]), ("0.002", "0.008", ["2.05", "8.21"])],
    ids=["trento", "verona"],
)
def test_the_contributo_contrattuale(firm: str, worker: str, paid: list[str]) -> None:
    """Art. 88 (C p. 76): the shares of the province on the INPS pay, 1,026.73.

    100 hours of a fixed-term worker, 787.13 + 239.60 of terzo elemento.
    """
    rate = FundRate(D(firm), D(worker), FundRateBase.INPS_PAY)
    stated = {
        "contractual_funds": frozenset({"eban_otd", "assistenza_contrattuale"}),
        "fund_rates": {"assistenza_contrattuale": rate},
    }

    found = amounts(otd_run("100", firm=stated), "assistenza_contrattuale")
    assert sorted(str(a) for a in found) == paid


def test_the_contributo_contrattuale_without_its_shares() -> None:
    """Named without a rate, nothing is posted and the run says so."""
    named = {"contractual_funds": frozenset({"eban", "assistenza_contrattuale"})}
    result = agri_run(firm=named)

    assert amounts(result, "assistenza_contrattuale") == []
    assert "contractual_fund_rate_unknown" in {i.code for i in result.issues}


def test_the_dues_of_a_delegation() -> None:
    """The amount the worker signed, withheld from the net."""
    result = agri_run(union_dues_from=date(2026, 3, 1), union_dues_amount=D(12))

    assert amounts(result, "union_dues") == [D(12)]
    assert result.period_gross == agri_run().period_gross


@pytest.mark.parametrize(
    ("ended", "withheld"), [(None, "50"), (_LAST, "300")], ids=["a-month", "the-end"]
)
def test_the_tools_lost(ended: date | None, withheld: str) -> None:
    """Fifty euro of three hundred a month, all that is left at the end."""
    cause = TerminationCause.RESIGNATION if ended else None
    loss = PersonalWithholding(
        "d",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        D(300),
        D(50),
        whole_at_end=True,
    )
    result = agri_run(
        employment_period=EmploymentPeriod(date(2020, 1, 1), ended, cause),
        personal_withholdings=(loss,),
    )

    assert amounts(result, "personal_withholding") == [D(withheld)]


def test_the_share_of_the_firm_for_the_cassa_is_income() -> None:
    """Allegato 7 (C p. 110): "concorre a formare il reddito del lavoratore".

    1% of 1,416.80, 14.17, is no money of the worker: 23% of it is 3.26, and the
    deductions of a higher income are 0.12 less.
    """
    share = BilateralFundEvent(_LAST, D(0), D("14.17"), fund="cassa_extra_legem")
    plain = agri_run(share)
    taxed = agri_run(replace(share, employer_amount_taxable=True))

    assert taxed.period_gross == plain.period_gross
    assert posted(taxed)["irpef"] - posted(plain)["irpef"] == D("3.38")
