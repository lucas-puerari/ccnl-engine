"""Legno arredamento: 45 more days of job protection, a third for fixed terms.

Renewal of 3 September 2026.  Art. 76 C (PDF p. 44), operai: with a certified
disability, or cancer and the other serious illnesses named, "ulteriori 45
giorni di calendario" after the 395, paid as letter B, 50%.  Art. 111 (p. 48),
impiegati: the same days, without a word on the pay; declared reading, the
half pay of the months after the sixth.

Art. 30, 2.2 (p. 28): for a fixed-term worker job protection and sick pay are
"pari a un terzo della durata del contratto a termine con un minimo di 30
giorni", and the pay "cessa alla scadenza del periodo di comporto".  The
engine counts the months of the contract as 30 days: 180 / 3 = 60.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SeriousIllnessKind, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_LEVEL = {_OPERAIO: "AS1", _IMPIEGATO: "AS2"}


def _company_pay(
    when: tuple[int, int],
    episode: SicknessEpisode,
    category: WorkerCategory,
    *,
    hired: date = date(2015, 1, 1),
    **employment: object,
) -> Decimal:
    result = month(
        _LEVEL[category],
        when,
        episode,
        hired=hired,
        category=category,
        employment=employment,
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]
    return sum(paid, Decimal(0))


@pytest.mark.parametrize(
    ("category", "certified", "october"),
    [
        pytest.param(_OPERAIO, "disability", "1151.25", id="operaio-disabled"),
        pytest.param(_OPERAIO, "cancer", "1151.25", id="operaio-cancer"),
        pytest.param(_OPERAIO, None, "354.23", id="operaio"),
        pytest.param(_IMPIEGATO, "disability", "1190.85", id="clerk-disabled"),
        pytest.param(_IMPIEGATO, "cancer", "1190.85", id="clerk-cancer"),
        pytest.param(_IMPIEGATO, None, "366.41", id="clerk"),
    ],
)
def test_the_45_days_after_the_395(
    category: WorkerCategory, certified: str | None, october: str
) -> None:
    """Ill from 10 September 2025: day 395 is 9 October 2026, day 440 later.

    Five steps: AS1 2,302.49 x 50% = 1,151.25, AS2 2,381.69 x 50% = 1,190.85
    for the whole month.  Without a certificate the days from 1 to 9 October
    alone, eight without the Sunday: 8/26 of it, 354.23 and 366.41.
    """
    cancer = certified == "cancer"
    episode = SicknessEpisode(
        "ill",
        date(2025, 9, 10),
        date(2026, 10, 31),
        serious_illness=cancer,
        serious_illness_kind=SeriousIllnessKind.ONCOLOGICAL if cancer else None,
    )
    roles = frozenset({"certified_disability"} if certified == "disability" else ())

    assert _company_pay((2026, 10), episode, category, roles=roles) == Decimal(october)


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
def test_no_45_days_before_the_signature(category: WorkerCategory) -> None:
    """Ill from 1 July 2025, day 395 is 30 July 2026: August pays nothing."""
    episode = SicknessEpisode("ill", date(2025, 7, 1), date(2026, 8, 31))
    roles = frozenset({"certified_disability"})

    assert _company_pay((2026, 8), episode, category, roles=roles) == 0


@pytest.mark.parametrize(
    ("category", "amount"), [(_OPERAIO, "173.65"), (_IMPIEGATO, "538.47")]
)
def test_a_third_of_a_six_month_contract(category: WorkerCategory, amount: str) -> None:
    """Ill from 10 July 2026: the 60th day is 7 September, six paid days.

    Impiegato 6 x 2,333.39 / 26 = 538.47.  Operaio 6 x 2,257.04 / 26 = 520.86
    less the INPS share, two thirds of it: 173.65 with the daily rounding.
    """
    episode = SicknessEpisode("ill", date(2026, 7, 10), date(2026, 9, 20))
    contract = FixedTerm(planned_months=6, renewals=0, term_ends_on=date(2026, 10, 31))

    paid = _company_pay(
        (2026, 9),
        episode,
        category,
        hired=date(2026, 5, 1),
        contract_type=contract,
        employment_period=EmploymentPeriod(date(2026, 5, 1)),
    )

    assert paid == Decimal(amount)
