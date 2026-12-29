"""The taxes of the TFR a household pays, settled by the worker.

Art. 23 c. 1 DPR 600/1973 does not list the household among the withholding
agents, so it withholds no separate tax (c. 2 lett. d).  Art. 11 c. 4 D.Lgs.
47/2000 on the 17% of the revaluations: "Se il trattamento di fine rapporto è
corrisposto da soggetti diversi da quelli indicati nei predetti articoli,
l'imposta sostitutiva di cui al comma 3 è complessivamente liquidata dal
soggetto percettore nella dichiarazione dei redditi".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    TfrFundBalance,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"


@pytest.mark.parametrize(
    ("ccnl_id", "quota"),
    [
        pytest.param(_LIVE_IN, "108.30", marks=pytest.mark.census(_LIVE_IN)),
        pytest.param(_REDUCED, "80.99", marks=pytest.mark.census(_REDUCED)),
        pytest.param(_HOURLY, "111.60", marks=pytest.mark.census(_HOURLY)),
    ],
)
def test_the_household_pays_the_tfr_whole(ccnl_id: str, quota: str) -> None:
    """Level BS, a fund of 1000, out on 31 January 2026: 1000 + quota + 3.63.

    Quota: the month, 1253.19 live-in, 937.19 live-in of art. 14 c. 2 and
    1291.33 non convivente, with 1/12 for the tredicesima and 1/12 for the
    ferie of the month (26 / 12 days of 26), over 13.5.  Revaluation to
    January: 1.5% / 12 + 75% x (100.4 x 1.214 / 121.5 - 1) = 0.363025%, 3.63;
    its 17%, 0.62, is given for the tax return and not taken off.  The fund
    states no ``revaluations`` nor ``advances``: only a tax would need them.
    """
    ended = date(2026, 1, 31)
    hired = date(2025, 1, 1)
    result = domestic_month(
        ccnl_id,
        "BS",
        1,
        TerminationTFREvent(ended),
        period=EmploymentPeriod(hired, ended, TerminationCause.DISMISSAL, False),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        tfr_fund=TfrFundBalance(2025, Decimal(1000)),
    )
    (revalued,) = (d for d in result.decisions if d.capability == "tfr_revaluation")
    due, tax = (d for d in result.decisions if d.capability == "termination_tfr")

    assert revalued.amount == Decimal("3.63")
    assert revalued.inputs["substitute_tax"] == Decimal(0)
    assert revalued.inputs["net_revaluation"] == Decimal("3.63")
    assert revalued.inputs["worker_substitute_tax"] == Decimal("0.62")
    assert due.reason_code == "tfr_due"
    assert due.amount == 1000 + Decimal(quota) + Decimal("3.63")
    assert (tax.reason_code, tax.amount) == ("not_withholding_agent", Decimal(0))
    assert not [i for i in result.issues if "tfr" in i.code]
