"""The sub-sectors that agree their diaria apart from the CCNL rule.

Tessile moda artigianato art. 85 (stesura 16 July 2024, PDF p. 112, sha256
a42631366ff40865c48517ad61ee7b93002a1a938945946741cff3161d30f310): the Area
Tessile/Moda pays "una diaria giornaliera da determinarsi direttamente o, in
difetto, dalle Organizzazioni territoriali competenti"; the CCNL prices only
the chimica and vetro trasferta.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

_DAY = date(2026, 3, 10)
_SHARE = TravelDailyShare(rate=Decimal("0.5"), base="pay", divisor=Decimal(25))


def _rules(*, agreed: bool) -> CcnlTravelAllowance:
    return CcnlTravelAllowance(
        daily_share=_SHARE,
        tfr_base="none",
        subsectors=("chimica", "vetro"),
        others_agreed=agreed,
    )


@pytest.mark.parametrize(
    ("subsector", "entitled"),
    [(None, False), ("ceramica", False), ("chimica", True), ("vetro", True)],
)
def test_an_employer_of_another_sector_is_paid_no_ccnl_diaria(
    subsector: str | None, entitled: bool
) -> None:
    """The main sector, stating none, and ceramica agree their diaria."""
    rules = _rules(agreed=True)
    terms = TravelTerms(rules=rules, ruleset="r", subsector=subsector)

    assert terms.in_subsector(rules, _DAY) is entitled


def test_without_the_clause_an_unknown_sector_is_rejected() -> None:
    """A CCNL of some sub-sectors only needs the employer's."""
    rules = _rules(agreed=False)

    with pytest.raises(MissingRuleError, match=r"state EmployerProfile\.subsector"):
        TravelTerms(rules=rules, ruleset="r").in_subsector(rules, _DAY)
