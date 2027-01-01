"""The three extra months several illnesses add to the comporto of one.

Edilizia Art. 66 (impiegati): one illness keeps the job 6, 9 or 12 months
by seniority, several illnesses 9, 12 or 15 within the window; "Per i tre
mesi aggiuntivi [...] l'impiegato ha diritto alla corresponsione
dell'intero trattamento economico per il primo mese e del 50% per i mesi
restanti".  The days of the comporto count past the comporto of one
illness take that rate, not the one of their illness.

Up to two years of seniority, an illness of 150 days from 1 January 2026,
a day of work, then a second illness from 2 June: its day ``k`` is day
``150 + k`` of the comporto.  The artigianato text counts the first extra
month as 31 days (184-214 of the 274), the industry text months of 30
(181-210 of the 270).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)

_FIRST = SicknessEpisode("a", date(2026, 1, 1), date(2026, 5, 30))
_SECOND = SicknessEpisode("b", date(2026, 6, 2), date(2026, 10, 31))
_HALF = Decimal("0.5")
_ONE = Decimal(1)


def _treatment(ccnl_id: str) -> CumulativeTreatment:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    sickness = rules.sickness_rules
    assert sickness is not None
    cumulation = sickness.cumulation
    assert cumulation is not None
    return CumulativeTreatment(
        sickness, cumulation, _SECOND, (_FIRST,), SicknessWorker()
    )


@pytest.mark.parametrize(
    ("ccnl_id", "count", "rate", "beyond"),
    [
        ("edilizia-artigianato-cna", 183, _ONE, False),
        ("edilizia-artigianato-cna", 214, _ONE, False),
        ("edilizia-artigianato-cna", 215, _HALF, False),
        ("edilizia-artigianato-cna", 274, _HALF, False),
        ("edilizia-artigianato-cna", 275, _ONE, True),
        ("edilizia-ance-impiegati", 180, _ONE, False),
        ("edilizia-ance-impiegati", 210, _ONE, False),
        ("edilizia-ance-impiegati", 211, _HALF, False),
        ("edilizia-ance-impiegati", 270, _HALF, False),
    ],
    ids=[
        "cna_single",
        "cna_first_month_end",
        "cna_second_month",
        "cna_last",
        "cna_past",
        "ance_single",
        "ance_first_month_end",
        "ance_second_month",
        "ance_last",
    ],
)
def test_extra_months_by_comporto_count(
    ccnl_id: str, count: int, rate: Decimal, beyond: bool
) -> None:
    """Day ``count - 150`` of the second illness, its own pay in full."""
    index = count - 150
    day = _SECOND.started_on + timedelta(days=index - 1)

    found = _treatment(ccnl_id).day(index, day)

    assert (found.rate, found.beyond_comporto) == (rate, beyond)


def test_extra_steps_need_a_single_comporto() -> None:
    """A band without the comporto of one illness has no extra months."""
    with pytest.raises(ValidationError, match="after the single_comporto_days"):
        SicknessSeniorityBand(
            seniority_months_from=0,
            full_pay_days=180,
            comporto_days=270,
            extra_steps=(SicknessDayBand(day_from=181, integration_rate=_ONE),),
        )


@pytest.mark.parametrize("day_from", [179, 180], ids=["before", "on"])
def test_extra_steps_start_after_the_single_comporto(day_from: int) -> None:
    """The extra months follow the comporto of one illness."""
    with pytest.raises(ValidationError, match="after the single_comporto_days"):
        SicknessSeniorityBand(
            seniority_months_from=0,
            full_pay_days=150,
            comporto_days=270,
            single_comporto_days=180,
            extra_steps=(SicknessDayBand(day_from=day_from, integration_rate=_ONE),),
        )


def test_extra_rate_of_a_band() -> None:
    """The first extra step holding the count, ``None`` outside them."""
    band = SicknessSeniorityBand(
        seniority_months_from=0,
        full_pay_days=150,
        comporto_days=270,
        single_comporto_days=180,
        extra_steps=(
            SicknessDayBand(day_from=181, day_until=211, integration_rate=_ONE),
            SicknessDayBand(day_from=211, day_until=271, integration_rate=_HALF),
        ),
    )

    assert [band.extra_rate(n) for n in (180, 181, 210, 211, 270, 271)] == [
        None,
        _ONE,
        _ONE,
        _HALF,
        _HALF,
        None,
    ]
