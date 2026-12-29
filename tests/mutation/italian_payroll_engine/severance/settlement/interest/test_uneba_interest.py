"""The legal interest of a TFR paid past three months (UNEBA art. 76, PDF p. 82).

"Il pagamento del trattamento di fine rapporto [...] deve avvenire entro tre
mesi dalla data di cessazione del servizio"; past them "l'interesse legale con
decorrenza dal giorno dell'effettiva cessazione del servizio".  Out on 31 March
2026 with 4,500: in time to 30 June, the 91st day; on 1 July 92 days at the
legal rate of 1.6%, 4,500 x 0.016 x 92 / 365 = 18.15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.severance.settlement.interest.models import LateTfrInterest
from tests.knowledge.italian_payroll_engine.termination.test_commercio_end_of_employment_text import (  # noqa: E501
    interest,
    settled,
)

pytestmark = pytest.mark.census("uneba-uneba")

_CCNL, _LATE = "uneba-uneba", date(2026, 7, 1)


@pytest.mark.parametrize(
    ("paid_on", "paid"),
    [(date(2026, 6, 30), "0"), (_LATE, "18.15"), (date(2026, 8, 28), "29.59")],
    ids=["last-day", "first-late-day", "150-days"],
)
def test_the_interest_runs_from_the_end(paid_on: date, paid: str) -> None:
    """Nothing within the three months, then every day since the end."""
    result = settled(paid_on, "0.016", _CCNL, "4S")

    assert interest(result, AccountKind.TFR_SETTLEMENT) == Decimal(paid)


def test_the_decision_names_the_term_and_the_days_since_the_end() -> None:
    """The term is 30 June; the days are 92, not one."""
    result = settled(_LATE, "0.016", _CCNL, "4S")
    (decision,) = (d for d in result.decisions if d.reason_code == "late_interest")

    assert decision.inputs["term"] == "2026-06-30"
    assert decision.inputs["days_late"] == "92"
    assert decision.inputs["interest_rate"] == Decimal("0.016")


def test_the_notice_asks_the_legal_rate() -> None:
    """One day past the term, the rate not stated."""
    result = settled(_LATE, None, _CCNL, "4S")
    (issue,) = (i for i in result.issues if "late_interest" in i.code)

    assert issue.message == (
        "the TFR is paid 1 days past its term of 2026-06-30: when the delay is "
        "not of the worker the CCNL owes the legal interest from the end of the "
        "employment; state TerminationTFREvent.official_rate, none is posted"
    )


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
