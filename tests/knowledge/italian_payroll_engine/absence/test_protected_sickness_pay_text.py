"""Contractual pay exclusions retain the ordinary job-protection count."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_ASSTEL = "telecomunicazioni-asstel"
_CINEMA = "cinema-audiovisivi-industria"
_SANITA = "sanita-privata-aiop-aris"
_TODAY = date(2026, 1, 5)
_DAILY = Decimal(100)


def _treatment(
    agreement: str, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...]
) -> CumulativeTreatment:
    """Use the bundled bands with the first seniority bracket.

    Returns:
        The treatment under the agreement for the recorded episodes.
    """
    work = bundled_repository().load_ccnl(agreement).work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    return CumulativeTreatment(
        rules, rules.cumulation, episode, earlier, SicknessWorker()
    )


@pytest.mark.census("telecomunicazioni-asstel")
def test_asstel_protected_pay() -> None:
    """Art. 36 c. 22: after 12 x 15 ordinary days, hospital pays 100 not 50."""
    first = date(2025, 1, 1)
    earlier = tuple(
        SicknessEpisode(
            str(n), first + timedelta(days=20 * n), first + timedelta(days=20 * n + 14)
        )
        for n in range(12)
    )
    stay = _treatment(
        _ASSTEL,
        SicknessEpisode("stay", _TODAY, _TODAY, hospital_stays=((_TODAY, _TODAY),)),
        earlier,
    )
    plain = _treatment(_ASSTEL, SicknessEpisode("sick", _TODAY, _TODAY), earlier)
    assert plain.paid_rate(_TODAY) * _DAILY == Decimal(50)
    assert stay.paid_rate(_TODAY) * _DAILY == Decimal(100)
    assert stay.chain_days(_TODAY) == 180
    assert stay.comporto_count(_TODAY) == 181


@pytest.mark.census("cinema-audiovisivi-industria")
def test_cinema_protected_pay() -> None:
    """Art. 35: 91 ordinary days plus one certified therapy day pays 100 not 50."""
    earlier = (SicknessEpisode("first", date(2025, 1, 1), date(2025, 4, 1)),)
    stay = ((_TODAY, _TODAY),)
    ordinary = _treatment(
        _CINEMA,
        SicknessEpisode("ordinary", _TODAY, _TODAY, hospital_stays=stay),
        earlier,
    )
    certified = _treatment(
        _CINEMA,
        SicknessEpisode("therapy", _TODAY, _TODAY, excluded_comporto_days=(_TODAY,)),
        earlier,
    )
    assert ordinary.paid_rate(_TODAY) * _DAILY == Decimal(50)
    assert certified.paid_rate(_TODAY) * _DAILY == Decimal(100)
    assert certified.chain_days(_TODAY) == 91
    assert certified.comporto_count(_TODAY) == 92


@pytest.mark.census("sanita-privata-aiop-aris")
def test_sanita_certified_stay() -> None:
    """After 365 days, an eligible hospital day pays 100 but others pay zero."""
    earlier = (SicknessEpisode("first", date(2025, 1, 1), date(2025, 12, 31)),)
    stay = ((_TODAY, _TODAY),)
    ordinary = SicknessEpisode("ordinary", _TODAY, _TODAY, hospital_stays=stay)
    certified = SicknessEpisode(
        "certified",
        _TODAY,
        _TODAY,
        hospital_stays=stay,
        excluded_comporto_days=(_TODAY,),
    )
    untreated = _treatment(_SANITA, ordinary, earlier)
    treatment = _treatment(_SANITA, certified, earlier)
    assert untreated.day(1, _TODAY).rate * _DAILY == Decimal(0)
    assert treatment.day(1, _TODAY).rate * _DAILY == Decimal(100)
    assert treatment.comporto_count(_TODAY) == 365
    assert treatment.chain_days(_TODAY) == 366


@pytest.mark.census("sanita-privata-aiop-aris")
def test_a_prolonged_relapse_crossing_day_540_keeps_the_job_to_600() -> None:
    """Art. 43 p. 58: 539 past days plus today's relapse reaches 540.

    No additional employer sick pay after day 365: the A1 daily amount is
    still 1,506.44 / 26 x 0, even as the job remains protected through 600.
    """
    first = date(2026, 3, 10)
    last = first + timedelta(days=61)
    past = (
        SicknessEpisode(
            "prior", first - timedelta(days=546), first - timedelta(days=8)
        ),
    )
    long = SicknessEpisode(
        "relapse",
        first,
        last,
        relapse_of="prior",
        serious_illness=True,
        hospital_stays=((first, last),),
    )
    treatment = _treatment(_SANITA, long, past)
    assert treatment.comporto_count(first) == 540
    end = first + timedelta(days=60)
    assert treatment.comporto_count(end) == 600
    assert not treatment.day(61, end).beyond_comporto
    assert treatment.day(61, end).rate * Decimal("57.94") == Decimal(0)
    assert treatment.day(62, last).beyond_comporto
