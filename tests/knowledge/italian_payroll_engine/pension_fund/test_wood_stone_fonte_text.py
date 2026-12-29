"""2014 signed CCNL art. 77, PDF p. 66.

The enrollee and firm each contribute 1% of the contractual tabellare
for Fon.Te. Wood D October 2026: 1% of EUR 1,674.71 = EUR 16.75 each;
stone 5: 1% of EUR 1,762.71 = EUR 17.63 each. Neither the three earned
seniority steps nor the cash-handling allowance enters this base. The 10%
statutory employer solidarity contribution on EUR 16.75 is EUR 1.68.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PeriodResult
from italian_payroll_engine.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.pension_fund.builders import posted, shares

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_fonte_without_worker_enrolment_does_not_withhold_contributions() -> None:
    """Art. 77 p. 66: no worker election means no Fon.Te. deduction.

    At wood D the elected worker and firm each pay EUR 16.75 in October;
    without election neither pays that amount or transfers TFR.
    """
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=11,
        employer=EmployerProfile(
            headcount=Headcount(10),
            subsector="legno",
            contractual_funds=frozenset({"sanarti"}),
        ),
    )
    assert posted(result) == (Decimal(0), Decimal(0), Decimal(0))


def test_fonte_election_changes_both_shares_and_tfr() -> None:
    """Art. 77 p. 66: elected 1% shares replace zero without enrolment."""
    employer = EmployerProfile(
        headcount=Headcount(10),
        subsector="legno",
        contractual_funds=frozenset({"sanarti"}),
    )

    def run(enrolled: bool) -> PeriodResult:
        """Use the same worker and firm on either side of the election.

        Returns:
            The run for the selected enrolment.
        """
        fund = (
            PensionFundEnrolment("FONTE", Decimal("0.01"), tfr_to_fund=True)
            if enrolled
            else NoPensionFund()
        )
        return commercio_run(
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="D",
            category=WorkerCategory.OPERAIO,
            month=11,
            employer=employer,
            pension_fund=fund,
        )

    absent = run(False)
    elected = run(True)
    assert posted(absent) == (Decimal(0), Decimal(0), Decimal(0))
    assert posted(elected) == shares("16.75", "16.75", "1.68")
    plain_tfr = next(d for d in absent.decisions if d.capability == "tfr")
    fund_tfr = next(d for d in elected.decisions if d.capability == "tfr")
    assert plain_tfr.amount == fund_tfr.amount == Decimal("126.86")
    assert plain_tfr.inputs["account"] == "tfr_accrual"
    assert fund_tfr.inputs["account"] == "pension_fund_tfr"
    assert elected.period_gross == absent.period_gross


def test_fonte_worker_elects_more_than_contractual_minimum() -> None:
    """Art. 77 p. 66 fixes firm's 1%; elected 2% of EUR 1674.71 is EUR 33.49."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=11,
        employer=EmployerProfile(
            headcount=Headcount(10),
            subsector="legno",
            contractual_funds=frozenset({"sanarti"}),
        ),
        pension_fund=PensionFundEnrolment("FONTE", Decimal("0.02"), tfr_to_fund=True),
    )
    assert posted(result) == shares("16.75", "33.49", "1.68")


@pytest.mark.parametrize(
    ("level", "sector", "share", "solidarity"),
    [("D", "legno", "16.75", "1.68"), ("5", "lapidei", "17.63", "1.76")],
)
def test_fonte_one_percent_on_each_sector_tabellare(
    level: str, sector: str, share: str, solidarity: str
) -> None:
    """The employee and employer fund shares read the table, not gross pay."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        month=11,
        employer=EmployerProfile(
            headcount=Headcount(10),
            subsector=sector,
            contractual_funds=frozenset({"sanarti"}),
        ),
        pension_fund=PensionFundEnrolment("FONTE", Decimal("0.01"), tfr_to_fund=True),
    )
    assert posted(result) == shares(share, share, solidarity)
