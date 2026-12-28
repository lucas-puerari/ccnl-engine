"""2014 signed CCNL art. 77, PDF p. 66.

The enrollee and firm each contribute 1% of the contractual tabellare
for Fon.Te. Wood D October 2026: 1% of EUR 1,674.71 = EUR 16.75 each;
stone 5: 1% of EUR 1,762.71 = EUR 17.63 each. Neither the three earned
seniority steps nor the cash-handling allowance enters this base. The 10%
statutory employer solidarity contribution on EUR 16.75 is EUR 1.68.
"""

from decimal import Decimal

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.inputs import PensionFundEnrolment, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run
from tests.knowledge.ccnl_engine.pension_fund.builders import posted, shares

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
