"""Distribuzione cooperativa artt. 162, 164 and 167 (CNEL 92765, pp. 91-93).

Art. 164 c. 3: the INPS days topped up "fino al raggiungimento del normale
trattamento economico complessivo"; declaration after art. 167: "non potrà
superare il 100% del normale trattamento economico complessivo netto". Art.
164 c. 5: "Ferma restando la corresponsione della normale retribuzione per i
primi tre giorni [...] l'integrazione a carico della cooperativa non è dovuta
per i giorni in cui l'INPS non corrisponda, per qualsiasi motivo, l'indennità".
Art. 162 (renewal of 2024, p. 61) c. 1: "il periodo eccedente i 180 giorni, per
anno solare, sia considerato di aspettativa senza retribuzione"; c. 3: for the
oncological worker "una ulteriore mensilità aggiuntiva a carico della
Cooperativa". DECLARED READING: "anno solare" is the 365 days before each day.

Level 4 earns 1,764.02 a month, 67.8469 a day (1/26). The worker pays 9.75667%
of contributions, which the INPS indemnity does not bear: one euro of it stands
for 1 / 0.9024333 = 1.10811 euro of pay.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import CCNL, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")

_START = date(2026, 1, 1)
_MARCH = (date(2026, 3, 2), date(2026, 3, 15))


def _day(
    number: int, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> tuple[Decimal, Decimal, bool]:
    work = load_ccnl(CCNL).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    pay = SickPayRules(load_sick_pay_rates(), True, work.sickness_rules)
    day = pay.treatment(episode, SicknessHistory((*earlier, episode)))(
        number, episode.started_on + timedelta(days=number - 1)
    )
    return day.carenza_rate, day.rate, day.beyond_comporto


def _sick_pay(result: PeriodResult) -> dict[str, Decimal]:
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    found = {}
    for name in ("carenza_pay", "inps_indemnity", "employer_integration"):
        amount = decision.inputs[name]
        assert isinstance(amount, Decimal)
        found[name] = amount
    return found


def test_the_carenza_at_the_normal_pay() -> None:
    """The first three days at the whole pay, as the INPS days."""
    episode = SicknessEpisode("a", _START, _START + timedelta(days=4))

    assert _day(1, episode) == (Decimal(1), Decimal(1), False)


def test_a_whole_month_of_illness_keeps_the_net_of_a_worked_one() -> None:
    """Topped up to the gross pay, the net was 68.13 above a month worked."""
    sick = SicknessEpisode("a", date(2026, 3, 1), date(2026, 3, 31))

    assert run(3, sick).period_net == run(3).period_net


def test_the_top_up_counts_the_indemnity_without_contributions() -> None:
    """Twelve days of absence, 2 to 15 March: three of carenza, nine of INPS.

    Nine days of pay are 610.62 (67.8469 x 9); INPS gives 50%, 305.31, worth
    305.31 x 1.10811 = 338.32 of pay: 610.61 - 338.32 = 272.29 to add.
    """
    assert _sick_pay(run(3, SicknessEpisode("a", *_MARCH))) == {
        "carenza_pay": Decimal("203.55"),
        "inps_indemnity": Decimal("305.31"),
        "employer_integration": Decimal("272.29"),
    }


def test_inps_refuses_the_days() -> None:
    """Art. 164 c. 5: the three days of carenza stay, 203.55; no top-up."""
    refused = SicknessEpisode("a", *_MARCH, inps_recognized=False)

    assert _sick_pay(run(3, refused)) == {
        "carenza_pay": Decimal("203.55"),
        "inps_indemnity": Decimal("0.00"),
        "employer_integration": Decimal("0.00"),
    }


def test_the_part_inps_cuts_in_hospital_is_not_made_up() -> None:
    """Art. 164 c. 4: without dependants INPS pays 2/5 in hospital, 122.12.

    The top-up stays that of the whole indemnity, 272.29.
    """
    hospital = SicknessEpisode(
        "a",
        *_MARCH,
        hospital_stays=((date(2026, 3, 5), date(2026, 3, 15)),),
        has_dependants=False,
    )

    assert _sick_pay(run(3, hospital)) == {
        "carenza_pay": Decimal("203.55"),
        "inps_indemnity": Decimal("122.12"),
        "employer_integration": Decimal("272.29"),
    }


@pytest.mark.parametrize(
    ("serious", "number", "rate", "beyond"),
    [
        (None, 180, "1", False),
        (None, 181, "1", True),
        (True, 181, "1", False),
        (True, 210, "1", False),
        (True, 211, "1", True),
    ],
    ids=["day-180", "day-181", "oncology-181", "oncology-210", "oncology-211"],
)
def test_180_days_in_365_across_the_new_year(
    *, serious: bool | None, number: int, rate: str, beyond: bool
) -> None:
    """Ill from 1 August 2026: day 180 is 27 January 2027, the last one paid.

    An oncological worker has one more month, to 26 February 2027.
    """
    episode = SicknessEpisode(
        "a", date(2026, 8, 1), date(2027, 3, 31), serious_illness=serious
    )

    assert _day(number, episode)[1:] == (Decimal(rate), beyond)


@pytest.mark.parametrize(
    ("later_from", "number", "beyond"),
    [
        (date(2026, 6, 1), 80, False),
        (date(2026, 6, 1), 81, True),
        (date(2027, 5, 1), 81, False),
        (date(2027, 5, 1), 180, False),
        (date(2027, 5, 1), 181, True),
    ],
    ids=["sum-180", "sum-181", "older-81", "older-180", "older-181"],
)
def test_the_illnesses_of_365_days_are_added(
    later_from: date, number: int, *, beyond: bool
) -> None:
    """100 sick days from 1 January to 10 April 2026, then another illness.

    From June 2026 they count: 80 more days reach 180.  From May 2027 they are
    more than 365 days old: the new illness has its own 180 days.
    """
    earlier = SicknessEpisode("a", _START, _START + timedelta(days=99))
    later = SicknessEpisode("b", later_from, later_from + timedelta(days=200))

    assert _day(number, later, (earlier,))[2] is beyond


def test_the_extra_month_of_an_oncological_worker_is_one_month_of_pay() -> None:
    """Ill from 1 January 2026: day 180 is 29 June, day 210 is 29 July.

    One day in June, 67.84, and 25 in July, 1,696.18: 1,764.02 in all.
    """
    ill = SicknessEpisode("a", _START, date(2026, 8, 31), serious_illness=True)
    plain = SicknessEpisode("a", _START, date(2026, 8, 31))
    extra = [
        _sick_pay(run(month, ill))["employer_integration"]
        - _sick_pay(run(month, plain))["employer_integration"]
        for month in (6, 7, 8)
    ]

    assert extra == [Decimal("67.84"), Decimal("1696.18"), Decimal("0.00")]
