"""Direct checks of certified protection and serious-illness pay bands."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.cumulation.year.serious.rules import (
    certified_limit,
    serious_rate,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.integration.band.models import SicknessDayBand
from italian_payroll_engine.sickness.integration.models import SicknessRulesChange
from tests.mutation.italian_payroll_engine.sickness.event.year import (
    test_rules as cases,
)

_LISTED = SeriousIllnessKind.CERTIFIED_LISTED_GRAVE_PATHOLOGY
_THERAPY = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
_FIRST, _NEXT = date(2026, 3, 10), date(2026, 3, 11)


@pytest.mark.parametrize(
    ("serious", "diagnosis", "expected"),
    [
        (True, _LISTED, 240),
        (True, _THERAPY, 365),
        (False, _THERAPY, None),
        (None, _LISTED, None),
        (True, SeriousIllnessKind.ONCOLOGICAL, None),
        (True, None, None),
    ],
)
def test_only_the_certified_clause_supplies_a_limit(
    *,
    serious: bool | None,
    diagnosis: SeriousIllnessKind | None,
    expected: int | None,
) -> None:
    """The two diagnoses have their own limits; a label alone does not qualify."""
    episode = cases._ill(
        _FIRST, serious_illness=serious, serious_illness_kind=diagnosis
    )
    terms = cases._RULES.model_copy(
        update={"other_serious_comporto_days": 240, "therapy_comporto_days": 365}
    )
    assert certified_limit(episode, terms) == expected


@pytest.mark.parametrize(
    ("serious", "diagnosis", "only_therapy", "window", "day", "count", "rate"),
    [
        (True, _THERAPY, True, True, _FIRST, 1, ".5"),
        (True, _THERAPY, True, True, _NEXT, 1, ".9"),
        (True, _LISTED, True, False, _FIRST, 3, None),
        (True, _LISTED, False, False, _FIRST, 3, ".5"),
        (False, _THERAPY, False, False, _FIRST, 3, None),
        (True, None, False, False, _FIRST, 2, None),
        (True, None, False, False, _FIRST, 5, None),
    ],
)
def test_dated_serious_pay_uses_the_window_count_if_present(
    *,
    serious: bool,
    diagnosis: SeriousIllnessKind | None,
    only_therapy: bool,
    window: bool,
    day: date,
    count: int,
    rate: str | None,
) -> None:
    """Two prior days put the episode's first and second days at 3 and 4."""
    treatment = cases._treatment(
        cases._ill(_FIRST, serious_illness=serious, serious_illness_kind=diagnosis),
        cases._ill(date(2026, 2, 1), 2),
    )
    band = SicknessDayBand(day_from=3, day_until=5, integration_rate=Decimal(".5"))
    before = treatment.rules.model_copy(
        update={
            "serious_day_bands": (band,),
            "serious_therapy_only": only_therapy,
            "comporto_windows": (
                ComportoWindow(
                    seniority_months_from=0, comporto_days=30, window_months=12
                ),
            )
            if window
            else (),
        }
    )
    after = before.model_copy(
        update={
            "serious_day_bands": (
                band.model_copy(update={"integration_rate": Decimal(".9")}),
            )
        }
    )
    dated = before.model_copy(
        update={"changes": (SicknessRulesChange(valid_from=_NEXT, rules=after),)}
    )
    found = serious_rate(replace(treatment, rules=dated), day, count)
    assert found == (None if rate is None else Decimal(rate))
