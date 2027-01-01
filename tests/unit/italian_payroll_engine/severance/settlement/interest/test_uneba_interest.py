"""The legal interest of a TFR paid past three months (UNEBA art. 76, PDF p. 82).

"Il pagamento del trattamento di fine rapporto [...] deve avvenire entro tre
mesi dalla data di cessazione del servizio"; past them "l'interesse legale con
decorrenza dal giorno dell'effettiva cessazione del servizio".  Out on 31 March
2026 with 4,500: in time to 30 June, the 91st day; on 1 July 92 days at the
legal rate of 1.6%, 4,500 x 0.016 x 92 / 365 = 18.15.
"""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.severance.settlement.interest.models import LateTfrInterest

pytestmark = pytest.mark.census("uneba-uneba")

_CCNL, _LATE = "uneba-uneba", date(2026, 7, 1)


@pytest.mark.parametrize(
    "term", [{}, {"within_days": 45, "within_months": 3}], ids=["none", "both"]
)
def test_the_term_is_in_days_or_in_months(term: dict[str, int]) -> None:
    """One of the two."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.late_tfr_interest is not None
    fields = {"points": 0, "provenance": work.late_tfr_interest.provenance} | term
    with pytest.raises(ValidationError, match="is in days or in months"):
        LateTfrInterest.model_validate(fields)
