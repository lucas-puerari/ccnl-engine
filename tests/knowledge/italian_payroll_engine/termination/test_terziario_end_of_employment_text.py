"""Confesercenti and DMO: the TFR paid late and the conventional seniority.

Confesercenti art. 255 (p. 164) and DMO art. 235 (p. 126): the TFR "non oltre 45
giorni dalla data di cessazione", then "un interesse del 2% superiore al tasso
ufficiale di sconto".  End 31 March 2026, term 15 May, paid on 14 June: 30 days.
4,500 at 2% + 2%: 4,500 x 0.04 x 30 / 365 = 14.79, taxed apart at the 23% of the
TFR, 3.40.

Confesercenti, Allegato 6 (p. 206), art. 108 of 1994: conventional seniority "agli
effetti del preavviso o della relativa indennità sostitutiva", "cumulabili fino al
limite di trentasei mesi".  Level IV, in service from 1 January 2023, dismissed on
31 March 2026 after 38 months: 20 days; with 24 months more, 62, 30 days.  Pay
1,257.46 + 524.22 + one increment of 20.66 = 1,802.34, with the ratei 2,102.73:
1,401.82 and 2,102.73.  A resignation keeps its days.

Confesercenti, protocol of the operatori di vendita, art. 17 (p. 345): in an
illness the twelfths of the 13th and the 14th are owed "limitatamente al periodo di
obbligatoria conservazione del posto".  OV1 with four years of service, ill for the
whole of 2026: eight months of the thirteenth, 1,220.04 x 8 / 12 = 813.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.termination.test_commercio_end_of_employment_text import (  # noqa: E501
    extra_month,
    interest,
    notice,
    settled,
)

pytestmark = [
    pytest.mark.census("terziario-confesercenti"),
    pytest.mark.census("dmo-federdistribuzione"),
]

_HIRED = date(2023, 1, 1)
_CONFESERCENTI = ("terziario-confesercenti", "IV")


@pytest.mark.parametrize(
    ("ccnl_id", "level"),
    [_CONFESERCENTI, ("dmo-federdistribuzione", "IV")],
    ids=["confesercenti", "dmo"],
)
def test_the_interest_of_a_tfr_paid_late(ccnl_id: str, level: str) -> None:
    """14.79 for 30 days; none on the 45th day; a notice without the rate."""
    late = settled(date(2026, 6, 14), "0.02", ccnl_id, level)
    in_time = settled(date(2026, 5, 15), "0.02", ccnl_id, level)
    unstated = settled(date(2026, 6, 14), None, ccnl_id, level)

    assert interest(late, AccountKind.TFR_SETTLEMENT) == Decimal("14.79")
    assert interest(late, AccountKind.SEPARATE_TAX) == Decimal("3.40")
    assert interest(in_time, AccountKind.TFR_SETTLEMENT) == 0
    assert interest(unstated, AccountKind.TFR_SETTLEMENT) == 0
    codes = [i.code for i in unstated.issues]
    assert "tfr_late_interest_rate_unstated" in codes


@pytest.mark.parametrize(
    ("months", "paid"),
    [(None, "1401.82"), (24, "2102.73")],
    ids=["none", "two-titles"],
)
def test_the_conventional_seniority(months: int | None, paid: str) -> None:
    """24 months take the service past the five years."""
    assert notice(_HIRED, months, employment=_CONFESERCENTI) == Decimal(paid)


def test_the_conventional_seniority_leaves_a_resignation_as_it_is() -> None:
    """The worker owes the notice of the service alone."""
    owed = notice(_HIRED, None, resigned=True, employment=_CONFESERCENTI)
    assert owed
    assert notice(_HIRED, 24, resigned=True, employment=_CONFESERCENTI) == owed


@pytest.mark.parametrize(
    ("hired", "paid"),
    [(date(2022, 1, 1), "813.36"), (date(2018, 1, 1), "1220.04")],
    ids=["eight-months", "twelve-months"],
)
def test_the_ratei_of_an_operator_stop_with_the_comporto(
    hired: date, paid: str
) -> None:
    """Eight months of comporto up to six years of service, twelve over."""
    amount = extra_month(hired, "thirteenth", ccnl_id="terziario-confesercenti")
    assert amount == Decimal(paid)
