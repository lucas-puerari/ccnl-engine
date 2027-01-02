"""Farmacie, urban and rural: Tabella B and the notice of arts. 69, 73 and 75.

CCNL of 7 September 2021.  Tabella B (PDF p. 58): the paga base of the rural
subsidised pharmacies.  Art. 73 (p. 27): 90 calendar days for the Quadri and
level 1, 60 for level 2, 45 for 3 and 4, 15 for 5 and 6.  Art. 69 (p. 27): a
firm that gives no notice pays the pay of the period "comprensiva dei ratei
di 13a e 14a mensilità"; art. 75 (p. 28): a worker who gives none loses "la
retribuzione di fatto", without them.  Art. 54 (p. 24) pays the EDR of 10.33
in 13 monthly payments, so not in the 14th.  Allegato II, E (p. 38): 45 days at the
end of an apprenticeship.  Art. 73 (p. 27): 30 days and not 90 for a graduate who
won a public competition.  Art. 78 (p. 28): a sickness stops the notice.  Art. 75
(p. 28): a firm that ends the notice of a resignation early owes the days left.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    both,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    terminate,
)

_URBAN = "farmacie-private-h121"
_RURAL = "farmacie-rurali-sussidiate-h121"
_INDEMNITY = "notice_indemnity_due"


@pytest.mark.census("farmacie-rurali-sussidiate-h121")
@pytest.mark.parametrize(
    ("level", "base"),
    [("Q1", "1602.21"), ("1", "1372.02"), ("6", "775.49")],
    ids=["q1", "first", "sixth"],
)
def test_the_rural_paga_base_of_tabella_b(level: str, base: str) -> None:
    """The payslip of October 2026."""
    result = regular_period(ccnl_id=_RURAL, level_code=level, month=10)

    assert amounts(result, "base_salary") == [Decimal(base)]


def _notice(ccnl: str, level: str, cause: TerminationCause) -> tuple[str, Decimal]:
    leaver = Leaver(ccnl, level, date(2025, 3, 1))
    result = terminate(leaver, date(2026, 10, 16), cause)
    (owed,) = (d for d in result.decisions if "unworked_days" in d.inputs)
    assert owed.amount is not None
    return str(owed.inputs["unworked_days"]), owed.amount


@pytest.mark.census("farmacie-private-h121")
@pytest.mark.parametrize(
    ("level", "days", "withheld"),
    [
        ("Q1", "90", "7036.11"),
        ("Q2", "90", "6419.91"),
        ("Q3", "90", "6209.91"),
        ("1", "90", "5909.91"),
        ("2", "60", "3495.76"),
        ("3", "45", "2489.25"),
        ("4", "45", "2314.13"),
        ("5", "15", "710.69"),
        ("6", "15", "663.63"),
    ],
)
def test_the_days_and_the_month_of_a_resignation(
    level: str, days: str, withheld: str
) -> None:
    """The month of October over 30 by the days: 1: 1,969.97 x 90 / 30."""
    paid = _notice(_URBAN, level, TerminationCause.RESIGNATION)

    assert paid == (days, Decimal(withheld))


@pytest.mark.census("farmacie-rurali-sussidiate-h121")
@pytest.mark.parametrize(
    ("level", "days", "withheld"),
    [
        ("Q1", "90", "6835.83"),
        ("Q2", "90", "6240.00"),
        ("Q3", "90", "6038.40"),
        ("1", "90", "5738.40"),
        ("2", "60", "3398.48"),
        ("3", "45", "2421.45"),
        ("4", "45", "2253.09"),
        ("5", "15", "692.71"),
        ("6", "15", "647.47"),
    ],
)
def test_the_rural_days_of_a_resignation(level: str, days: str, withheld: str) -> None:
    """The TOTALE of Tabella B (p. 58) by the days: 1: 1,912.80 x 90 / 30."""
    paid = _notice(_RURAL, level, TerminationCause.RESIGNATION)

    assert paid == (days, Decimal(withheld))


@pytest.mark.parametrize(
    ("ccnl", "amount"),
    [
        pytest.param(
            _URBAN, "6892.31", marks=pytest.mark.census("farmacie-private-h121")
        ),
        pytest.param(
            _RURAL,
            "6692.22",
            marks=pytest.mark.census("farmacie-rurali-sussidiate-h121"),
        ),
    ],
    ids=["urban", "rural"],
)
def test_the_indemnity_of_the_firm_holds_the_ratei(ccnl: str, amount: str) -> None:
    """Level 1, 90 days: three months of M + M/12 + (M - 10.33)/12."""
    paid = _notice(ccnl, "1", TerminationCause.DISMISSAL)

    assert paid == ("90", Decimal(amount))


@both("3490.43", "3390.38")
def test_a_pharmacist_is_not_kept_after_the_apprenticeship(
    ccnl: str, amount: Decimal
) -> None:
    """Forty-five days, a month and a half of M + M/12 + (M - 10.33)/12.

    M is level 1 with one increment: 1,995.27, and 1,938.10 in a rural pharmacy.
    """
    end = date(2026, 3, 31)
    leaver = Leaver(ccnl, "1", date(2023, 4, 1), contract=apprentice_until(end))
    owed = decision(terminate(leaver, end), _INDEMNITY)

    assert (owed.inputs["unworked_days"], owed.amount) == ("45", amount)


@both("2145.87", "2088.70")
def test_the_winner_of_a_competition_owes_thirty_days(
    ccnl: str, amount: Decimal
) -> None:
    """Area Q3, three increments: a month, 2,069.97 + 75.90 and 2,012.80 + 75.90."""
    leaver = Leaver(
        ccnl, "Q3", date(2020, 1, 1), roles=frozenset({"public_competition_winner"})
    )
    result = terminate(leaver, date(2026, 3, 31), TerminationCause.RESIGNATION)
    (owed,) = (d for d in result.decisions if "unworked_days" in d.inputs)

    assert (owed.inputs["unworked_days"], owed.amount) == ("30", amount)


@both("1559.41", "1519.85")
def test_a_sickness_stops_the_notice(ccnl: str, amount: Decimal) -> None:
    """Told on 16 March, the 45 days run from 1 April; sick 1 to 10 April.

    They end on 25 May and not on 15 May: out on 30 April, 25 days are owed.
    Three increments: (M + M/12 + (M - 10.33)/12) x 25 / 30, M = 1,604.70.
    """
    leaver = Leaver(ccnl, "4", date(2020, 1, 1), category=WorkerCategory.IMPIEGATO)
    result = terminate(
        leaver,
        date(2026, 3, 16),
        ended=date(2026, 4, 30),
        sickness=(SicknessEpisode("s", date(2026, 4, 1), date(2026, 4, 10)),),
    )
    owed = decision(result, _INDEMNITY)

    assert (owed.inputs["unworked_days"], owed.amount) == ("25", amount)


@both("1808.91", "1763.02")
def test_the_firm_ends_the_notice_of_a_resignation_early(
    ccnl: str, amount: Decimal
) -> None:
    """Resigned on 2 March, notice from 16 March to 29 April, sent away on the 31st.

    Twenty-nine days are left: 1,871.29 x 29 / 30.
    """
    result = terminate(
        Leaver(ccnl, "4", date(2020, 1, 1)),
        date(2026, 3, 2),
        TerminationCause.RESIGNATION,
        ended=date(2026, 3, 31),
        early_end=True,
    )
    owed = decision(result, _INDEMNITY)

    assert (owed.inputs["unworked_days"], owed.amount) == ("29", amount)
