"""Direct tests of certified hospital days in a sickness chain."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.count.rules import count_day
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode


@pytest.mark.parametrize(
    ("hospital", "therapy", "year", "expected"),
    [
        (False, False, False, 6),
        (True, False, False, 4),
        (False, True, False, 3),
        (True, True, False, 2),
        (True, True, True, 3),
    ],
)
def test_hospital_and_therapy_count_once(
    hospital: bool, therapy: bool, year: bool, expected: int
) -> None:
    """Use only documented stays to date, including prior linked episodes."""
    first, second, third = (date(2026, 8, n) for n in (1, 2, 3))
    fifth, sixth, seventh, eighth = (date(2026, 8, n) for n in (5, 6, 7, 8))
    prior = SicknessEpisode(
        "prior",
        first,
        third,
        hospital_stays=((first, first),),
        excluded_comporto_days=(first, second),
    )
    relapse = SicknessEpisode(
        "relapse",
        fifth,
        eighth,
        relapse_of="prior",
        hospital_stays=((sixth, sixth), (eighth, eighth)),
        excluded_comporto_days=(fifth, eighth),
    )
    work = load_ccnl("gas-acqua-utilitalia").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rules = work.sickness_rules.model_copy(
        update={
            "comporto_chain_hospital_excluded": hospital,
            "excluded_treatment_days": therapy,
            "comporto_calendar_year": year,
        }
    )
    treatment = YearTreatment(
        rules, relapse, (prior,), SicknessWorker(), lambda _: Decimal(1), offset=3
    )
    assert count_day(treatment, 6, seventh, treatment.chain) == expected
